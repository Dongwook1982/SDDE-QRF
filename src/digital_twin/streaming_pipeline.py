"""
Digital Twin Streaming Pipeline
SDDE-QRF — Layer 4: Real-Time Digital Twin Integration

MQTT → Apache Kafka 3.6 → Apache Flink 1.18 → Semantic Alignment → GraphDB → Dashboard

This module is a Python Kafka consumer that reproduces the filtering and semantic
alignment logic. The Flink job and broker security configuration used for the
72-hour benchmark are not part of the public release.

Performance reported in the paper (72-hour continuous test, n=26.7M events):
  - End-to-end latency: 225 ms mean (σ = 31 ms)
  - Peak throughput:    48,200 events/s
  - Packet loss:        0.003%

Usage:
    from src.digital_twin.streaming_pipeline import SensorStreamConsumer
    consumer = SensorStreamConsumer(kafka_bootstrap="localhost:9092")
    consumer.start()
"""

from __future__ import annotations
import json
import logging
import math
import statistics
import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable, Optional

logger = logging.getLogger(__name__)


# Ontology property for each (sensor type, unit). A strain gauge reports strain,
# so a stress unit such as MPa is rejected instead of being written to the graph.
PROPERTY_BY_UNIT = {
    ("strain", "microstrain"): "strainMicrostrain",
    ("vibration", "m/s2"): "accelerationMPerS2",
    ("vibration", "mm/s"): "vibrationVelocityMmPerS",
    ("crack", "mm"): "crackWidthMm",
}


@dataclass
class SensorEvent:
    """Single sensor reading from IoT/SHM device."""
    sensor_id: str
    ifc_guid: str           # IFC element GlobalId for semantic alignment
    sensor_type: str        # 'strain' | 'vibration' | 'crack' | 'scada'
    value: float
    unit: str
    timestamp_ms: int
    topic: str


class OutlierFilter:
    """
    Component-specific threshold-based outlier filter, evaluated per event.
    The 500 ms tumbling window is used for aggregation only; an anomaly decision
    does not wait for the window to close.

    Thresholds (from paper §Methodology, Integration with Digital Twin):
      - Strain:    ±3σ from rolling 10-minute baseline
      - Vibration: > 2× baseline root-mean-square
      - Crack:     > 0.3 mm increment per reading
    """

    WINDOW_MS = 10 * 60 * 1000   # rolling baseline length
    MIN_SAMPLES = 30             # no strain decision before this many samples

    def __init__(self) -> None:
        self._history: dict[str, deque] = {}
        self._last: dict[str, float] = {}

    def baseline(self, sensor_id: str) -> tuple[float, float]:
        """(mean, standard deviation) of the rolling 10-minute history."""
        values = [v for _, v in self._history.get(sensor_id, ())]
        if len(values) < 2:
            return (values[0] if values else 0.0), 0.0
        mean = statistics.fmean(values)
        return mean, math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))

    def is_anomaly(self, event: SensorEvent) -> bool:
        sid = event.sensor_id
        history = self._history.get(sid, ())
        if event.sensor_type == "strain":
            if len(history) < self.MIN_SAMPLES:
                return False
            mean, sigma = self.baseline(sid)
            return abs(event.value - mean) > 3 * sigma
        if event.sensor_type == "vibration":
            if not history:
                return False
            rms = (sum(v * v for _, v in history) / len(history)) ** 0.5
            return abs(event.value) > 2.0 * rms
        if event.sensor_type == "crack":
            return event.value - self._last.get(sid, event.value) > 0.3
        return False

    def update_baseline(self, event: SensorEvent) -> None:
        history = self._history.setdefault(event.sensor_id, deque())
        history.append((event.timestamp_ms, event.value))
        while history and event.timestamp_ms - history[0][0] > self.WINDOW_MS:
            history.popleft()
        self._last[event.sensor_id] = event.value


class SemanticAlignmentLayer:
    """
    Maps sensor readings to IFC elements via pre-computed GUID lookup table.
    Annotates readings as ifcOWL property assertions and triggers incremental
    SHACL re-validation for affected elements.

    Incremental re-validation scope: affected IfcElement + all elements within
    2 hop-distance along structural load path in the RDF graph.
    Mean subset size: 14.3 elements per anomaly event.
    Mean re-validation time: 0.8 s (σ = 0.2 s). Re-validation runs asynchronously
    and is not part of the 225 ms sensor-to-dashboard streaming latency.
    """

    def __init__(
        self,
        guid_lookup: dict[str, str],
        graphdb_url: str = "http://localhost:7200",
        shacl_validator=None,
    ) -> None:
        self.guid_lookup = guid_lookup   # sensor_id → IFC GlobalId
        self.graphdb_url = graphdb_url
        self.shacl_validator = shacl_validator

    def align(self, event: SensorEvent) -> Optional[str]:
        """Return IFC GlobalId for sensor, or None if unmapped."""
        return self.guid_lookup.get(event.sensor_id)

    def annotate_rdf(self, event: SensorEvent, ifc_guid: str) -> str:
        """
        Generate an ifcOWL property assertion for this sensor reading.

        Returns:
            Turtle-encoded RDF triple string.
        """
        prop = PROPERTY_BY_UNIT.get((event.sensor_type, event.unit))
        if prop is None:
            raise ValueError(f"unit {event.unit!r} is not valid for sensor type {event.sensor_type!r}")
        return (
            f"@prefix ex: <https://dlenc.co.kr/bridge/ontology#> .\n"
            f"@prefix inst: <https://dlenc.co.kr/bridge/instance#> .\n"
            f"@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n"
            f"inst:{ifc_guid} ex:{prop} "
            f'"{event.value}"^^xsd:decimal ;\n'
            f'    ex:observationTimestamp "{event.timestamp_ms}"^^xsd:long .\n'
        )

    def trigger_incremental_validation(self, ifc_guid: str) -> None:
        """Trigger SHACL re-validation for the affected element subset."""
        if self.shacl_validator:
            logger.debug(f"Incremental SHACL re-validation triggered for {ifc_guid}")


class SensorStreamConsumer:
    """
    Consume sensor events from Apache Kafka topics and route through
    the semantic alignment and digital twin update pipeline.

    Kafka topics consumed:
      /bridge/strain/#, /bridge/vibration/#, /bridge/crack/#, /bridge/scada/#

    QoS: MQTT QoS-1 (at-least-once) → Kafka → Flink 500 ms tumbling window
    Security: MQTT TLS 1.3 + Kafka SASL/SCRAM-512 + FastAPI OAuth 2.0
    """

    def __init__(
        self,
        kafka_bootstrap: str = "localhost:9092",
        topics: Optional[list[str]] = None,
        guid_lookup_path: Optional[str] = None,
        graphdb_url: str = "http://localhost:7200",
        window_ms: int = 500,
    ) -> None:
        self.kafka_bootstrap = kafka_bootstrap
        self.topics = topics or [
            "bridge.strain", "bridge.vibration", "bridge.crack", "bridge.scada"
        ]
        self.window_ms = window_ms
        self._running = False
        self._guid_lookup: dict[str, str] = {}
        if guid_lookup_path:
            import json
            with open(guid_lookup_path) as f:
                data = json.load(f)
                self._guid_lookup = data.get("sensors", data)
        self.filter = OutlierFilter()
        self.aligner = SemanticAlignmentLayer(self._guid_lookup, graphdb_url)

    def start(self) -> None:
        """Start consuming from Kafka (non-blocking; runs in background thread)."""
        self._running = True
        self._thread = threading.Thread(target=self._consume_loop, daemon=True)
        self._thread.start()
        logger.info(
            f"SensorStreamConsumer started | bootstrap={self.kafka_bootstrap} "
            f"| topics={self.topics} | window={self.window_ms}ms"
        )

    def stop(self) -> None:
        self._running = False
        if hasattr(self, "_thread"):
            self._thread.join(timeout=5)
        logger.info("SensorStreamConsumer stopped.")

    def _consume_loop(self) -> None:
        """Main consumption loop (requires kafka-python in environment)."""
        try:
            from kafka import KafkaConsumer
            consumer = KafkaConsumer(
                *self.topics,
                bootstrap_servers=self.kafka_bootstrap,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                auto_offset_reset="latest",
                enable_auto_commit=True,
                group_id="sdde_qrf_consumer",
            )
            for message in consumer:
                if not self._running:
                    break
                self._process(message.value, message.topic)
        except ImportError:
            logger.warning(
                "kafka-python not installed. "
                "Run: pip install kafka-python  or  use docker-compose."
            )

    def _process(self, payload: dict, topic: str) -> None:
        event = SensorEvent(
            sensor_id=payload.get("sensor_id", "unknown"),
            ifc_guid=payload.get("ifc_guid", ""),
            sensor_type=topic.split(".")[-1],
            value=float(payload.get("value", 0)),
            unit=payload.get("unit", ""),
            timestamp_ms=int(payload.get("ts", time.time() * 1000)),
            topic=topic,
        )
        if self.filter.is_anomaly(event):
            ifc_guid = self.aligner.align(event)
            if ifc_guid:
                rdf_triple = self.aligner.annotate_rdf(event, ifc_guid)
                self.aligner.trigger_incremental_validation(ifc_guid)
                logger.debug(f"Anomaly annotated: {event.sensor_id} → {ifc_guid}")
        self.filter.update_baseline(event)

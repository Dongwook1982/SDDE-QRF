# System Architecture

## Four-Layer Framework

```
┌─────────────────────────────────────────────────────────────────────┐
│ Layer 4: Digital Twin & Decision Support                            │
│  MQTT (TLS 1.3) → Kafka 3.6 → Flink 1.18 → Semantic Alignment     │
│  225 ms mean latency | 26.7M events | 72 hr continuous test        │
├─────────────────────────────────────────────────────────────────────┤
│ Layer 3: Compliance Checking & QA/QC                                │
│  PySHACL 0.23 | 134 SHACL shapes | Deterministic (σ=0)            │
│  18.4 min validation | 81.9% recall | FN rate 18.1%                │
├─────────────────────────────────────────────────────────────────────┤
│ Layer 2: Semantic Rule Base                                         │
│  134 SHACL shapes + 22 SWRL rules | Protégé 5.6 | Apache Jena 4.9 │
│  Expert-verified: κ=0.84 (5 reviewers) | KDS + AASHTO + Eurocode  │
├─────────────────────────────────────────────────────────────────────┤
│ Layer 1: Data Standardization                                       │
│  IFC 4.3 + ifcOWL | GeoSPARQL | MQTT IoT | RDFLib + GraphDB 10    │
│  2.1 GB IFC model → 1,847,432 RDF triples                          │
└─────────────────────────────────────────────────────────────────────┘
```

## Software Component Map

```
src/ifc_parser/ifc_to_rdf.py        ← IfcOpenShell 0.7.0 + RDFLib 6.3
src/compliance/swrl_engine.py       ← SWRL rule evaluation (public release)
scripts/audit_inconsistencies.py    ← inconsistency audit
src/compliance/shacl_validator.py   ← PySHACL 0.23
src/digital_twin/streaming_pipeline.py ← Kafka consumer (Flink job not public)
```

## Deployment Architecture (configuration used in the paper)

```
[Field Sensors] → MQTT (QoS-1, TLS 1.3, Mosquitto 2.0)
    → [Apache Kafka 3.6]  (SASL/SCRAM-512)
    → [Apache Flink 1.18] (per-event filter; 500 ms window for aggregation)
    → [Semantic Alignment] (RDFLib + Jena)
    → [GraphDB 10]        (RDF triple store)
    → [FastAPI 0.109]     (OAuth 2.0 REST endpoint)
    → [Unity/Cesium 2023] (3D digital twin dashboard)
```

## Security Layers

| Component | Security |
|---|---|
| MQTT | TLS 1.3 encryption |
| Kafka | SASL/SCRAM-512 authentication |
| REST API | OAuth 2.0 token authentication |
| Data | Anonymized IFC (GUID hashing) |

"""
IFC to RDF Serialization Pipeline
SDDE-QRF — Layer 1: Data Standardization

Converts IFC 4.3 files to ifcOWL-annotated RDF triples using IfcOpenShell 0.7.0.
Reference: Pauwels and Terkaj (2016); Terkaj and Šojić (2015).

Usage:
    from src.ifc_parser.ifc_to_rdf import IFCtoRDFConverter
    converter = IFCtoRDFConverter("model.ifc", "ontology/bridge_ontology.ttl")
    graph = converter.convert()
    graph.serialize("output.ttl", format="turtle")
"""

from __future__ import annotations
import logging
from decimal import Decimal
from pathlib import Path
from typing import Optional

import ifcopenshell
import ifcopenshell.util.element as ifc_util
from rdflib import Graph, Namespace, URIRef, Literal, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD

logger = logging.getLogger(__name__)

# Namespaces
IFC   = Namespace("https://standards.buildingsmart.org/IFC/DEV/IFC4_3/OWL#")
EX    = Namespace("https://dlenc.co.kr/bridge/ontology#")
INST  = Namespace("https://dlenc.co.kr/bridge/instance#")


class IFCtoRDFConverter:
    """
    Convert an IFC 4.3 file to an RDF graph serialized in ifcOWL format.

    Args:
        ifc_path: Path to the IFC 4.3 file.
        ontology_path: Path to the bridge ontology (.ttl).
        include_geometry: Whether to include geometric representations (default False
                          for SHACL validation pipelines — geometry increases triple count
                          substantially without benefit for rule checking).
    """

    # Every class targeted by at least one shape or SWRL rule. v1.0.0 omitted
    # IfcPile, IfcRailing, IfcCurtainWall, IfcSpace, IfcBuildingStorey,
    # IfcOrganization and IfcStructuralMember, so shapes on them never fired.
    SUPPORTED_CLASSES = [
        "IfcColumn", "IfcBeam", "IfcSlab", "IfcWall", "IfcMember",
        "IfcBuildingElementProxy", "IfcTendon", "IfcCovering", "IfcPile",
        "IfcRailing", "IfcCurtainWall", "IfcSpace", "IfcBuildingStorey",
        "IfcOrganization", "IfcStructuralMember", "IfcTypeObject", "IfcElement",
    ]

    def __init__(
        self,
        ifc_path: str | Path,
        ontology_path: Optional[str | Path] = None,
        include_geometry: bool = False,
        merge_ontology: bool = False,
    ) -> None:
        self.ifc_path = Path(ifc_path)
        self.ontology_path = Path(ontology_path) if ontology_path else None
        self.include_geometry = include_geometry
        self.merge_ontology = merge_ontology
        self._model: Optional[ifcopenshell.file] = None
        self._graph: Optional[Graph] = None

    def _load_model(self) -> ifcopenshell.file:
        if self._model is None:
            logger.info(f"Loading IFC file: {self.ifc_path}")
            self._model = ifcopenshell.open(str(self.ifc_path))
            logger.info(
                f"Loaded {self.ifc_path.name}: "
                f"{len(list(self._model.by_type('IfcProduct')))} IfcProduct entities"
            )
        return self._model

    def _init_graph(self) -> Graph:
        g = Graph()
        g.bind("ifc",  IFC)
        g.bind("ex",   EX)
        g.bind("inst", INST)
        g.bind("owl",  OWL)
        g.bind("xsd",  XSD)

        # Optional: merge the ontology. Off by default because rdfs:domain
        # axioms would add inferred types and make unrelated shapes fire.
        if self.merge_ontology and self.ontology_path and self.ontology_path.exists():
            g.parse(str(self.ontology_path), format="turtle")
            logger.info(f"Loaded ontology: {self.ontology_path}")

        return g

    def _element_to_uri(self, element: ifcopenshell.entity_instance) -> URIRef:
        guid = element.GlobalId if hasattr(element, "GlobalId") else str(element.id())
        return INST[guid]

    def _add_property_sets(
        self,
        g: Graph,
        element: ifcopenshell.entity_instance,
        element_uri: URIRef,
    ) -> None:
        """Extract property set values and add as RDF triples."""
        try:
            psets = ifc_util.get_psets(element)
        except Exception:
            return

        for pset_name, props in psets.items():
            # Presence of the property set itself (COMP_07 to COMP_09)
            g.add((element_uri, EX[pset_name], Literal(True)))
            for prop_name, value in props.items():
                if value is None or prop_name == "id":
                    continue
                g.add((element_uri, EX[self._camel_case(prop_name)], self._literal(value)))

    @staticmethod
    def _literal(value) -> Literal:
        """Typed literal. bool is tested first: bool is a subclass of int."""
        if isinstance(value, bool):
            return Literal(value, datatype=XSD.boolean)
        if isinstance(value, (int, float)):
            return Literal(Decimal(repr(value)), datatype=XSD.decimal)
        return Literal(str(value))

    @staticmethod
    def _camel_case(name: str) -> str:
        """IFC PascalCase to ontology lowerCamelCase: LoadCapacity -> loadCapacity.

        v1.0.0 lower-cased the whole first token (LoadCapacity -> loadcapacity),
        which did not match any sh:path in the SHACL library.
        """
        parts = name.replace("-", "_").split("_")
        head = parts[0][:1].lower() + parts[0][1:]
        return head + "".join(p[:1].upper() + p[1:] for p in parts[1:])

    def _add_schema_attributes(self, g: Graph, element, uri: URIRef) -> None:
        """Assert IFC schema attributes and relations used by completeness shapes."""
        def put(name, value):
            if value not in (None, "", ()):
                g.add((uri, EX[name], self._literal(value)))

        put("Name", getattr(element, "Name", None))
        put("description", getattr(element, "Description", None))
        if getattr(element, "ObjectPlacement", None) is not None:
            put("objectPlacement", True)
        if getattr(element, "Representation", None) is not None:
            put("productRepresentation", True)
        put("elevation", getattr(element, "Elevation", None))
        if getattr(element, "IsTypedBy", None):
            put("typeObjectReference", element.IsTypedBy[0].RelatingType.GlobalId)
        for rel in getattr(element, "HasAssociations", None) or ():
            if rel.is_a("IfcRelAssociatesMaterial"):
                put("materialConstituentSet", True)
                put("materialLayers", True)
            elif rel.is_a("IfcRelAssociatesClassification"):
                put("classificationReference", True)

    def convert(self) -> Graph:
        """
        Execute IFC → RDF conversion.

        Returns:
            rdflib.Graph with all serialized triples.
        """
        model = self._load_model()
        g = self._init_graph()

        entity_count = 0
        triple_count_before = len(g)

        for ifc_class in self.SUPPORTED_CLASSES:
            try:
                elements = model.by_type(ifc_class)
            except RuntimeError:  # class absent from this schema version
                continue
            for element in elements:
                uri = self._element_to_uri(element)

                # rdf:type triple
                g.add((uri, RDF.type, IFC[ifc_class]))

                # rdfs:label from element Name
                if hasattr(element, "Name") and element.Name:
                    g.add((uri, RDFS.label, Literal(element.Name)))

                # GlobalId
                if hasattr(element, "GlobalId"):
                    g.add((uri, EX.GlobalId, Literal(element.GlobalId)))

                # Schema attributes and relations
                self._add_schema_attributes(g, element, uri)

                # Property sets
                self._add_property_sets(g, element, uri)

                entity_count += 1

        triple_count = len(g) - triple_count_before
        logger.info(
            f"Conversion complete: {entity_count} entities → "
            f"{triple_count:,} new RDF triples (total in graph: {len(g):,})"
        )
        self._graph = g
        return g

    def serialize(
        self, output_path: str | Path, fmt: str = "turtle"
    ) -> Path:
        """Serialize the RDF graph to a file."""
        if self._graph is None:
            self.convert()
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self._graph.serialize(str(out), format=fmt)
        logger.info(f"Serialized RDF graph to {out} ({fmt})")
        return out

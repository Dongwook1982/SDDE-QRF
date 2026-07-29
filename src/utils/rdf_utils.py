"""RDF utility functions for SDDE-QRF pipeline."""
from rdflib import Graph, Namespace
EX   = Namespace("https://dlenc.co.kr/bridge/ontology#")
IFC  = Namespace("https://standards.buildingsmart.org/IFC/DEV/IFC4_3/OWL#")
INST = Namespace("https://dlenc.co.kr/bridge/instance#")

def load_graph(path: str, fmt: str = "turtle") -> Graph:
    g = Graph()
    g.bind("ex", EX); g.bind("ifc", IFC); g.bind("inst", INST)
    g.parse(path, format=fmt)
    return g

def count_entities(g: Graph, ifc_class: str = "IfcElement") -> int:
    from rdflib.namespace import RDF
    return sum(1 for _ in g.subjects(RDF.type, IFC[ifc_class]))

"""
Minimal executor for the SWRL rule file (SDDE-QRF, Layer 2).

Parses swrl_rules/bridge_structural_rules.swrl (human-readable SWRL syntax) and
evaluates every rule on an RDF graph. Supported atoms:

    IfcClass(?x)                class atom
    ex:property(?x, ?y)         data or object property atom
    swrlb:<builtin>(...)        lessThan, greaterThan, multiply, divide, pow

For swrlb arithmetic built-ins the first argument is the result, as in the W3C
SWRL submission: multiply(?z, ?x, ?y) means ?z = ?x * ?y.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

IFC = Namespace("https://standards.buildingsmart.org/IFC/DEV/IFC4_3/OWL#")
EX = Namespace("https://dlenc.co.kr/bridge/ontology#")

COMPARE = {"lessThan": lambda a, b: a < b, "greaterThan": lambda a, b: a > b}
ARITH = {
    "multiply": lambda *v: _product(v),
    "divide": lambda a, b: a / b,
    "pow": lambda a, b: a ** b,
}
ATOM = re.compile(r"([\w:]+)\(([^()]*)\)")


def _product(values):
    out = 1.0
    for v in values:
        out *= v
    return out


@dataclass
class Rule:
    rule_id: str
    title: str
    body: list
    flag: str
    message: str


@dataclass
class SwrlFinding:
    rule_id: str
    focus_node: str
    flag: str
    message: str


def parse_rules(path: str | Path) -> list[Rule]:
    text = Path(path).read_text(encoding="utf-8")
    blocks = re.split(r"^# ─── RULE (S\d{2}): (.*?)\s*─*\s*$", text, flags=re.M)
    rules = []
    for rid, title, block in zip(blocks[1::3], blocks[2::3], blocks[3::3]):
        code = "\n".join(l for l in block.splitlines() if not l.lstrip().startswith("#"))
        body, head = code.split("->")
        atoms = [(n, [a.strip() for a in args.split(",")]) for n, args in ATOM.findall(body)]
        flag = re.search(r"ex:complianceFlag\(\?\w+,\s*ex:(\w+)\)", head).group(1)
        msg = re.search(r'ex:violationMessage\(\?\w+,\s*"(.*)"\)', head).group(1)
        rules.append(Rule(rid, title.strip(), atoms, flag, msg))
    return rules


def _term(token, binding):
    if token.startswith("?"):
        return binding[token]
    if token.startswith("ex:"):
        return EX[token[3:]]
    return float(token)


def _num(value) -> float:
    return float(value.toPython()) if isinstance(value, Literal) else float(value)


def _solve(graph, atoms, binding):
    if not atoms:
        yield binding
        return
    (name, args), rest = atoms[0], atoms[1:]
    if name.startswith("swrlb:"):
        op = name[6:]
        if op in COMPARE:
            if COMPARE[op](_num(_term(args[0], binding)), _num(_term(args[1], binding))):
                yield from _solve(graph, rest, binding)
        else:
            result = ARITH[op](*(_num(_term(a, binding)) for a in args[1:]))
            yield from _solve(graph, rest, {**binding, args[0]: result})
    elif len(args) == 1:
        for s in graph.subjects(RDF.type, IFC[name.split(":")[-1]]):
            yield from _solve(graph, rest, {**binding, args[0]: s})
    else:
        subject, prop, target = binding[args[0]], EX[name[3:]], args[1]
        for o in graph.objects(subject, prop):
            if target.startswith("?"):
                yield from _solve(graph, rest, {**binding, target: o})
            else:
                want = _term(target, binding)
                if o == want or (isinstance(want, URIRef) and str(o) == want.split("#")[-1]):
                    yield from _solve(graph, rest, binding)


def evaluate(graph: Graph, rules: list[Rule]) -> list[SwrlFinding]:
    found = set()
    for rule in rules:
        subject = rule.body[0][1][0]
        for b in _solve(graph, rule.body, {}):
            found.add((rule.rule_id, str(b[subject]), rule.flag, rule.message))
    return [SwrlFinding(*f) for f in sorted(found)]

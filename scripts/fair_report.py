"""Build the FAIR ontology report from FOOPS results and SHACL validation.

For each ontology file it shows:
  - the original FOOPS score (FOOPS's own overall_score, all checks),
  - the BATMACHINE score (FOOPS checks minus those excluded in fair_profile.json),
  - the SHACL result against the BATMACHINE shapes.

Report only: always exits 0.

Usage:
  python scripts/fair_report.py --profile fair_profile.json \
      --shapes shapes/batmachine_ontology_shapes.ttl \
      --results-dir fair_ontologies \
      --out report.md  FILE [FILE ...]
"""

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF
from rdflib.util import guess_format

SH = Namespace("http://www.w3.org/ns/shacl#")


def norm_id(check_id):
    # Newer FOOPS writes IDs as URLs ("https://w3id.org/foops/test/CN1"),
    # older ones as plain IDs; some both ways, e.g. "OM5.1" and "OM5_1".
    return check_id.rstrip("/").rsplit("/", 1)[-1].upper().replace(".", "_")


def results_json_name(path):
    return "result_" + path.replace("/", "__") + ".json"


def check_ratio(check):
    run = check.get("total_tests_run") or 0
    if run > 0:
        return (check.get("total_passed_tests") or 0) / run
    return 1.0 if check.get("status") == "ok" else 0.0


def status_label(score, thresholds):
    if score is None:
        return "⚪ No result"
    if score > thresholds["excellent"]:
        return "🟢 Excellent"
    if score > thresholds["warning"]:
        return "🟡 Warning"
    return "🔴 Poor"


def foops_scores(result_file, excluded):
    """Return (foops_pct, batmachine_pct, failed_kept_checks, excluded_ids_run).

    excluded_ids_run: excluded checks FOOPS actually ran for this file.
    """
    if not result_file.exists():
        return None, None, [], set()
    data = json.loads(result_file.read_text(encoding="utf-8"))
    foops = float(data.get("overall_score") or 0) * 100
    checks = data.get("checks", [])
    excluded_run = {norm_id(c["id"]) for c in checks} & excluded
    kept = [c for c in checks if norm_id(c["id"]) not in excluded]
    if not kept:
        return foops, None, [], excluded_run
    batmachine = sum(check_ratio(c) for c in kept) / len(kept) * 100
    failed = [c for c in kept if check_ratio(c) < 1.0]
    return foops, batmachine, failed, excluded_run


def shacl_check(ontology_path, shapes_graph):
    """Return (summary text, list of (severity, focus, message))."""
    data = Graph()
    try:
        data.parse(ontology_path, format=guess_format(ontology_path) or "turtle")
    except Exception as exc:  # unparseable file
        return "❌ Parse error", [("Violation", ontology_path, str(exc).splitlines()[0])]

    conforms, results, _ = validate(
        data, shacl_graph=shapes_graph, inference="none",
        advanced=True,  # needed for the SPARQL target in the shapes
    )
    issues = []
    for r in results.subjects(RDF.type, SH.ValidationResult):
        severity = str(results.value(r, SH.resultSeverity)).split("#")[-1]
        focus = str(results.value(r, SH.focusNode))
        message = str(results.value(r, SH.resultMessage) or "")
        issues.append((severity, focus, message))
    issues.sort()

    violations = sum(1 for s, _, _ in issues if s == "Violation")
    warnings = sum(1 for s, _, _ in issues if s == "Warning")
    if conforms and not warnings:
        return "✅ Conforms", issues
    if conforms:
        return f"✅ Conforms ({warnings} warnings)", issues
    return f"❌ {violations} violations, {warnings} warnings", issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--shapes", required=True)
    ap.add_argument("--results-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("files", nargs="*")
    args = ap.parse_args()

    profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    excluded = {norm_id(c["id"]) for c in profile["excluded_checks"]}
    thresholds = profile["status_thresholds"]
    shapes = Graph().parse(args.shapes, format="turtle")

    lines = [
        "## 🦉 FAIR Ontology Quality Report",
        "",
        f"**FOOPS score:** FOOPS's own overall score, unchanged (for a local file FOOPS "
        f"runs its file checks only; the web checks need a public ontology URI). "
        f"**BATMACHINE score:** FOOPS checks scored against the {profile['name']} "
        f"({len(excluded)} checks excluded, see below). Status follows the BATMACHINE score.",
        "",
        "| File | FOOPS score | BATMACHINE score | Status | SHACL |",
        "| :--- | :---: | :---: | :---: | :--- |",
    ]
    details = []

    if not args.files:
        lines.append("| ⚠️ No ontology files found | | | | |")

    excluded_seen = set()   # excluded checks FOOPS ran for at least one file
    any_foops = False
    for path in args.files:
        foops, batmachine, failed, excluded_run = foops_scores(
            Path(args.results_dir) / results_json_name(path), excluded
        )
        excluded_seen |= excluded_run
        any_foops = any_foops or foops is not None
        shacl_summary, issues = shacl_check(path, shapes)
        fmt = lambda v: "n/a" if v is None else f"{v:.1f}%"
        lines.append(
            f"| `{path}` | {fmt(foops)} | **{fmt(batmachine)}** | "
            f"{status_label(batmachine, thresholds)} | {shacl_summary} |"
        )

        if failed or issues or foops is None:
            details += ["", f"<details><summary><code>{path}</code>: details</summary>", ""]
            if foops is None:
                details += ["FOOPS produced no result for this file.", ""]
            if failed:
                details += ["**FOOPS checks not fully passed (counted in BATMACHINE score):**", ""]
                for c in failed:
                    details.append(
                        f"- `{norm_id(c['id'])}` {c.get('title', '')}: "
                        f"{c.get('total_passed_tests', 0)}/{c.get('total_tests_run', 0)}. "
                        f"{c.get('explanation', '')}"
                    )
                details.append("")
            if issues:
                details += ["**SHACL:**", ""]
                for severity, focus, message in issues:
                    details.append(f"- {severity}: `{focus}`: {message}")
            details += ["", "</details>"]

    lines += details
    lines += ["", "### Checks excluded from the BATMACHINE score", ""]
    if any_foops and not excluded_seen:
        lines += [
            "> ℹ️ FOOPS ran none of these checks in this run. When it assesses a local file "
            "it skips the web checks (content negotiation, URI resolution, registries), "
            "so the FOOPS and BATMACHINE scores are the same. The exclusions only make a "
            "difference when FOOPS assesses a published ontology by its URI.",
            "",
        ]
    lines += ["| Check | Status | Run by FOOPS? | Reason |", "| :--- | :--- | :---: | :--- |"]
    for c in profile["excluded_checks"]:
        seen = "yes" if norm_id(c["id"]) in excluded_seen else "no"
        lines.append(f"| `{c['id']}` | {c['status']} | {seen} | {c['reason']} |")

    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report written to {args.out}")


if __name__ == "__main__":
    main()

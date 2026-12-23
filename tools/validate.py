#!/usr/bin/env python3
"""Offline consistency checks; never scans targets or executes reviewed skill content."""
from __future__ import annotations
import argparse
import fnmatch
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "integrity.json"
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
SECTIONS = ("## Inputs", "## Operating boundary", "## Evidence and confidence",
            "## Workflow", "## Quality gates", "## Deliverable",
            "## Example invocation", "## Reference starting points")

# Local-only material: never hashed into the release manifest. Mirrors .gitignore.
PRIVATE_DIRS = {".git", "__pycache__", ".venv", "private-evidence", "reports-private"}
PRIVATE_FILES = (".env", ".env.*", "*.py[cod]", ".DS_Store", "Thumbs.db")

def is_private(rel: Path):
    return (any(part in PRIVATE_DIRS for part in rel.parts) or
            any(fnmatch.fnmatchcase(rel.name, pattern) for pattern in PRIVATE_FILES))

def asset_key(name):
    """Comparison key so case, width or spacing variants cannot bypass an exclusion."""
    return " ".join(unicodedata.normalize("NFKC", name).split()).casefold()

def read_json(path: Path):
    def reject_duplicates(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate JSON key: {key}")
            out[key] = value
        return out
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicates)

def is_text(x):
    return isinstance(x, str) and bool(x.strip())

def exact(obj, fields, location, errors):
    if not isinstance(obj, dict):
        errors.append(f"{location}: expected object")
        return False
    if set(obj) != set(fields):
        errors.append(f"{location}: fields differ: missing={sorted(set(fields)-set(obj))}, extra={sorted(set(obj)-set(fields))}")
        return False
    return True

def strings(x, name, errors, required=False):
    if (not isinstance(x, list) or (required and not x) or
        not all(is_text(i) for i in x) or len(set(x)) != len(x)):
        errors.append(f"{name}: expected unique nonblank strings")
        return False
    return True

def require_text(obj, fields, loc, errors):
    for field in fields:
        if not is_text(obj[field]):
            errors.append(f"{loc}.{field}: expected nonblank text")

def one_of(value, options, loc, errors):
    if not isinstance(value, str) or value not in options:
        errors.append(f"{loc}: invalid value")

def check_report(report):
    errors = []
    if not exact(report, ("schema_version", "assessment_id", "scope", "coverage", "findings", "limitations"), "report", errors):
        return errors
    if report["schema_version"] != "1.0":
        errors.append("schema_version: must be 1.0")
    require_text(report, ("assessment_id",), "report", errors)
    scope = report["scope"]
    assets = []
    if exact(scope, ("authorized_assets", "allowed_actions", "excluded_assets"), "scope", errors):
        if strings(scope["authorized_assets"], "scope.authorized_assets", errors, True):
            assets = scope["authorized_assets"]
        strings(scope["allowed_actions"], "scope.allowed_actions", errors, True)
        if strings(scope["excluded_assets"], "scope.excluded_assets", errors):
            if {asset_key(a) for a in assets} & {asset_key(a) for a in scope["excluded_assets"]}:
                errors.append("scope: authorized and excluded assets overlap")
    strings(report["limitations"], "limitations", errors)
    coverage = report["coverage"]
    covered = set()
    if not isinstance(coverage, list) or not coverage:
        errors.append("coverage: at least one row required")
    else:
        for i, row in enumerate(coverage):
            loc = f"coverage[{i}]"
            if not exact(row, ("area", "asset", "state", "basis"), loc, errors):
                continue
            require_text(row, ("area", "asset", "basis"), loc, errors)
            one_of(row["state"], ("checked", "blocked", "not-checked", "not-applicable"), loc+".state", errors)
            if row["asset"] not in assets:
                errors.append(loc+": asset outside authorized scope")
            if is_text(row["asset"]) and is_text(row["area"]):
                key = (row["asset"], row["area"])
                if key in covered:
                    errors.append(loc+": duplicate area/asset")
                covered.add(key)
        missing = set(assets) - {a for a, _ in covered}
        if missing:
            errors.append("coverage: no row for every authorized asset")
    findings = report["findings"]
    seen = set()
    if not isinstance(findings, list):
        errors.append("findings: expected list")
        return errors
    for i, f in enumerate(findings):
        loc = f"findings[{i}]"
        if not exact(f, ("id", "title", "asset", "status", "severity", "confidence", "evidence", "impact", "remediation", "priority_rationale", "verification"), loc, errors):
            continue
        require_text(f, ("title", "asset", "impact", "remediation", "priority_rationale"), loc, errors)
        ident = f["id"]
        if not isinstance(ident, str) or not ID.fullmatch(ident):
            errors.append(loc+".id: invalid")
        elif ident in seen:
            errors.append(loc+".id: duplicate")
        else:
            seen.add(ident)
        if f["asset"] not in assets:
            errors.append(loc+": asset outside authorized scope")
        one_of(f["status"], ("confirmed", "suspected", "resolved", "observation"), loc+".status", errors)
        one_of(f["severity"], ("critical", "high", "medium", "low", "informational", "unknown"), loc+".severity", errors)
        one_of(f["confidence"], ("high", "medium", "low"), loc+".confidence", errors)
        direct_failure = direct_fix = False
        if not isinstance(f["evidence"], list):
            errors.append(loc+".evidence: expected list")
        else:
            for j,e in enumerate(f["evidence"]):
                eloc = f"{loc}.evidence[{j}]"
                if exact(e, ("kind", "purpose", "locator", "basis"), eloc, errors):
                    require_text(e, ("locator", "basis"), eloc, errors)
                    one_of(e["kind"], ("direct", "indirect"), eloc+".kind", errors)
                    one_of(e["purpose"], ("failure", "fix", "context"), eloc+".purpose", errors)
                    if e["kind"] == "direct" and is_text(e["locator"]) and is_text(e["basis"]):
                        direct_failure |= e["purpose"] == "failure"
                        direct_fix |= e["purpose"] == "fix"
        verified = f["verification"]
        state = None
        if exact(verified, ("state", "basis", "independent"), loc+".verification", errors):
            state = verified["state"]
            one_of(state, ("not-run", "blocked", "failed", "passed", "not-applicable"), loc+".verification.state", errors)
            one_of(verified["independent"], ("yes", "no", "unknown"), loc+".verification.independent", errors)
            require_text(verified, ("basis",), loc+".verification", errors)
            if verified["independent"] == "yes" and state in ("not-run", "blocked", "not-applicable"):
                errors.append(loc+": independent verification cannot be reported without executed verification")
        if f["status"] == "confirmed" and not direct_failure:
            errors.append(loc+": confirmed finding needs direct failure evidence")
        if f["status"] == "resolved" and (not direct_failure or not direct_fix or state != "passed"):
            errors.append(loc+": resolved finding needs direct original/fix evidence and passed verification")
        if f["status"] == "confirmed" and state == "passed":
            errors.append(loc+": confirmed unresolved finding conflicts with passed fix verification; use resolved if supported")
    return errors

def release_gate(report):
    """Advisory only; does not establish remediation, coverage completeness or compliance."""
    errors = check_report(report)
    if errors:
        raise ValueError("; ".join(errors))
    findings, coverage = report["findings"], report["coverage"]
    serious = ("critical", "high", "unknown")
    blockers = [f["id"] for f in findings if f["status"] == "confirmed" and f["severity"] in ("critical", "high")]
    # A serious item without a demonstrated failure still needs an owner decision.
    uncertain = [f["id"] for f in findings
                 if (f["status"] in ("suspected", "observation") and f["severity"] in serious)
                 or (f["status"] == "confirmed" and f["severity"] == "unknown")]
    unresolved = [f["id"] for f in findings if f["status"] in ("confirmed", "suspected")]
    gaps = [f'{r["asset"]}: {r["area"]}' for r in coverage if r["state"] in ("blocked", "not-checked")]
    checked = {r["asset"] for r in coverage if r["state"] == "checked"}
    unassessed = [a for a in report["scope"]["authorized_assets"] if a not in checked]
    if blockers:
        decision = "hold"
    elif gaps or unassessed or uncertain or report["limitations"]:
        decision = "insufficient-evidence"
    else:
        decision = "candidate-for-human-review"
    return {"decision": decision, "confirmed_blockers": blockers,
            "priority_uncertainties": uncertain, "unresolved_findings": unresolved,
            "coverage_gaps": gaps, "unassessed_assets": unassessed,
            "limitations": report["limitations"],
            "note": "Advisory gate only; human approval and complete, accurate evidence are required."}

def repo_files(root):
    found = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if is_private(rel):
            continue
        # Do not traverse symlink directories or read symlink files.
        if p.is_symlink():
            raise ValueError(f"symlink not permitted in release: {rel}")
        if p.is_file() and rel.as_posix() != MANIFEST:
            found[rel.as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return found

def check_repo(root=ROOT, integrity=True):
    errors = []
    try:
        hashes = repo_files(root)
        catalog = read_json(root / "catalog.json")
        if not isinstance(catalog, dict) or set(catalog) != {"version", "skills"} or not isinstance(catalog["skills"], list):
            return ["catalog: invalid structure"]
        names = set()
        for s in catalog["skills"]:
            if not exact(s, ("name","category","description","path","related","example"), "catalog entry", errors):
                continue
            name = s["name"]
            if not isinstance(name,str) or len(name)>64 or not NAME.fullmatch(name) or name in names:
                errors.append(f"catalog: invalid/duplicate name {name!r}")
                continue
            names.add(name)
            expected = f"skills/{name}/SKILL.md"
            if s["path"] != expected or expected not in hashes:
                errors.append(f"{name}: invalid/missing skill path")
                continue
            require_text(s, ("category","description","example"), name, errors)
            strings(s["related"], name+".related", errors)
            content = (root/expected).read_text(encoding="utf-8")
            lines = content.splitlines()
            if len(lines)<5 or lines[0]!="---" or lines[1]!=f"name: {name}" or not lines[2].startswith("description: ") or lines[3]!="---":
                errors.append(f"{name}: invalid frontmatter")
            else:
                description = json.loads(lines[2][len("description: "):])
                if description != s["description"] or not is_text(description) or len(description)>1024:
                    errors.append(f"{name}: invalid description or catalog drift")
            if len(lines)>500 or any(x not in content for x in SECTIONS):
                errors.append(f"{name}: missing sections or oversized skill")
        actual = {p.split("/")[1] for p in hashes if re.fullmatch(r"skills/[^/]+/SKILL\.md", p)}
        if names != actual or not names:
            errors.append("catalog: skill directories do not match catalog")
        for s in catalog["skills"]:
            if isinstance(s, dict) and isinstance(s.get("related"),list):
                for n in s["related"]:
                    if not isinstance(n,str) or n not in names:
                        errors.append(f"{s.get('name')}: unknown related skill")
        if integrity:
            expected_hashes = read_json(root/MANIFEST)
            if hashes != expected_hashes:
                errors.append("integrity: manifest differs from repository content; review drift")
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as exc:
        errors.append(f"repository: {exc}")
    return errors

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("repo", help="validate catalog, skill structure and release hashes")
    sub.add_parser("refresh-integrity", help="recalculate hashes after a reviewed source change")
    for command in ("report", "gate"):
        q = sub.add_parser(command)
        q.add_argument("file", type=Path)
    args = p.parse_args()
    try:
        if args.command == "refresh-integrity":
            errors = check_repo(integrity=False)
            if not errors:
                old = read_json(ROOT/MANIFEST) if (ROOT/MANIFEST).is_file() else {}
                new = repo_files(ROOT)
                for label, names in (("added", set(new)-set(old)), ("removed", set(old)-set(new)),
                                     ("changed", {n for n in set(new)&set(old) if new[n] != old[n]})):
                    for name in sorted(names):
                        print(f"{label}: {name}")
                (ROOT/MANIFEST).write_text(json.dumps(new, indent=2, sort_keys=True)+"\n", encoding="utf-8", newline="\n")
        elif args.command == "repo":
            errors = check_repo()
        else:
            report = read_json(args.file)
            errors = check_report(report)
            if not errors and args.command == "gate":
                print(json.dumps(release_gate(report), indent=2))
                return 0
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        print("PASS: structural and consistency checks (not a security certification)")
        return 0
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        # Do not echo the contents of an invalid report.
        print(f"Validation failed: {type(exc).__name__}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())

import copy
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from validate import check_repo, check_report, release_gate, read_json, repo_files

class ReportTests(unittest.TestCase):
    def setUp(self):
        self.report = read_json(ROOT/"tests/fixtures/example-report.json")
        self.finding = self.report["findings"][0]

    def direct(self, purpose):
        return {"kind":"direct","purpose":purpose,"locator":"synthetic-fixture: example","basis":"synthetic example evidence"}

    def test_valid_suspected(self):
        self.assertEqual(check_report(self.report), [])
        self.assertEqual(release_gate(self.report)["decision"], "insufficient-evidence")

    def test_confirmed_needs_direct_failure(self):
        self.finding["status"] = "confirmed"
        self.assertTrue(check_report(self.report))
        self.finding["evidence"].append(self.direct("context"))
        self.assertTrue(check_report(self.report))
        self.finding["evidence"].append(self.direct("failure"))
        self.assertEqual(check_report(self.report), [])
        self.assertEqual(release_gate(self.report)["decision"], "hold")

    def test_resolution_requires_original_fix_and_pass(self):
        self.finding["status"] = "resolved"
        self.finding["evidence"] = [self.direct("failure")]
        self.assertTrue(check_report(self.report))
        self.finding["evidence"].append(self.direct("fix"))
        self.assertTrue(check_report(self.report))
        self.finding["verification"]["state"] = "passed"
        self.assertEqual(check_report(self.report), [])

    def test_fabricated_independence(self):
        self.finding["verification"]["independent"] = "yes"
        self.assertTrue(check_report(self.report))

    def test_outside_scope(self):
        self.finding["asset"] = "unauthorized-third-party"
        self.assertTrue(check_report(self.report))

    def test_scope_overlap(self):
        self.report["scope"]["excluded_assets"].append("fictional-notes-service")
        self.assertTrue(check_report(self.report))

    def test_duplicate_id(self):
        self.report["findings"].append(copy.deepcopy(self.finding))
        self.assertTrue(check_report(self.report))

    def test_no_coverage(self):
        self.report["coverage"] = []
        self.assertTrue(check_report(self.report))

    def test_checked_is_not_certification(self):
        self.report["findings"] = []
        self.report["limitations"] = []
        self.report["coverage"] = [self.report["coverage"][0]]
        self.assertEqual(release_gate(self.report)["decision"], "candidate-for-human-review")

    def test_unknown_suspected(self):
        self.finding["severity"] = "unknown"
        self.report["coverage"] = [self.report["coverage"][0]]
        self.report["limitations"] = []
        self.assertEqual(release_gate(self.report)["decision"], "insufficient-evidence")

    def test_missing_asset_coverage(self):
        self.report["scope"]["authorized_assets"].append("second-synthetic-asset")
        self.assertTrue(check_report(self.report))

    def test_malformed_values(self):
        self.finding["severity"] = []
        self.finding["verification"]["state"] = {}
        self.assertTrue(check_report(self.report))

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.json"
            p.write_text('{"a":1,"a":2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                read_json(p)

class GateTests(unittest.TestCase):
    def setUp(self):
        self.report = read_json(ROOT/"tests/fixtures/example-report.json")
        self.finding = self.report["findings"][0]
        self.report["limitations"] = []
        self.report["coverage"] = self.report["coverage"][:1]

    def test_nothing_checked_is_not_a_candidate(self):
        self.report["findings"] = []
        self.report["coverage"][0]["state"] = "not-applicable"
        result = release_gate(self.report)
        self.assertEqual(result["decision"], "insufficient-evidence")
        self.assertEqual(result["unassessed_assets"], ["fictional-notes-service"])

    def test_serious_observation_needs_decision(self):
        self.finding.update(status="observation", severity="critical", evidence=[])
        self.assertEqual(release_gate(self.report)["decision"], "insufficient-evidence")

    def test_unrated_confirmed_needs_decision(self):
        self.finding.update(status="confirmed", severity="unknown", evidence=[
            {"kind":"direct","purpose":"failure","locator":"synthetic","basis":"synthetic"}])
        self.assertEqual(release_gate(self.report)["decision"], "insufficient-evidence")

    def test_medium_finding_is_listed(self):
        self.finding["severity"] = "medium"
        result = release_gate(self.report)
        self.assertEqual(result["decision"], "candidate-for-human-review")
        self.assertEqual(result["unresolved_findings"], ["SYN-001"])

    def test_exclusion_cannot_be_bypassed(self):
        for variant in ("Fictional-Notes-Service", " fictional-notes-service ", "ｆictional-notes-service"):
            self.report["scope"]["excluded_assets"] = [variant]
            self.assertTrue(check_report(self.report), repr(variant))

class SkillTests(unittest.TestCase):
    def setUp(self):
        self.skills = read_json(ROOT/"catalog.json")["skills"]

    def test_boundaries_name_real_skills(self):
        names = {s["name"] for s in self.skills}
        for s in self.skills:
            self.assertIn("Not for ", s["description"], s["name"])
            boundary = s["description"].split("Not for ", 1)[1]
            for target in re.findall(r"\buse ([a-z]+(?:-[a-z]+)+)", boundary):
                self.assertIn(target, names - {s["name"]})

    def test_shared_safety_text_does_not_drift(self):
        blocks = set()
        for s in self.skills:
            text = (ROOT/s["path"]).read_text(encoding="utf-8")
            blocks.add(text[text.index("## Operating boundary"):text.index("## Workflow")])
        self.assertEqual(len(blocks), 1)

class RepositoryTests(unittest.TestCase):
    def test_catalog_and_hashes(self):
        self.assertEqual(check_repo(ROOT), [])

    def test_modified_skill_detected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"repo"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git","__pycache__"))
            p=target/"skills/secure-code-review/SKILL.md"
            p.write_text(p.read_text(encoding="utf-8")+"\nchanged\n", encoding="utf-8")
            self.assertTrue(any("integrity:" in e for e in check_repo(target)))

    def test_undeclared_file_detected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"repo"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git","__pycache__"))
            (target/"added.txt").write_text("synthetic", encoding="utf-8")
            self.assertTrue(any("integrity:" in e for e in check_repo(target)))

    def test_private_files_never_enter_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"repo"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git","__pycache__"))
            for name in ("private-evidence/client.log", "reports-private/r.json", ".env", ".env.local", ".venv/x.py", ".DS_Store"):
                p=target/name
                p.parent.mkdir(exist_ok=True)
                p.write_text("synthetic", encoding="utf-8")
            self.assertEqual(set(repo_files(target)), set(repo_files(ROOT)))
            self.assertEqual(check_repo(target), [])

    def test_symlink_detected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"repo"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git","__pycache__"))
            try:
                (target/"link").symlink_to(target/"README.md")
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable")
            self.assertTrue(any("symlink" in e for e in check_repo(target)))

if __name__ == "__main__":
    unittest.main()

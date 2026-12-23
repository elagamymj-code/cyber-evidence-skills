# Finding and release contract

The machine-readable contract lives in [report.schema.json](../schemas/report.schema.json).
The schema and dependency-free validator check field shape, labels, and internal consistency. They cannot determine whether claimed evidence is true, whether all required areas were examined, whether a reviewer actually was independent, or whether the assessment is lawful or accurate.

## Key distinctions

- **Status**: confirmed (direct evidence of a control failure), suspected (plausible but unconfirmed), resolved (direct original/fix evidence and successful verification), observation (context, not a demonstrated weakness).
- **Severity**: conditional impact estimate, separated from confidence and urgency. Unknown is valid for insufficient evidence.
- **Confidence**: strength and completeness of evidence, not the impact.
- **Evidence**: locator and concise sanitized basis; direct or indirect. Purpose states failure, fix or context. Keep sensitive underlying artifacts outside this repo.
- **Verification state**: not-run, blocked, failed, passed, not-applicable. State what was actually performed. Independence yes/no/unknown must reflect a genuine separate evaluator.
- **Coverage**: checked, blocked, not-checked, not-applicable. Every authorized asset requires at least one coverage row, but that is only a minimum structural check. Name meaningful control areas and list why a control is not applicable.
- **Priority**: rationale based on actual local risk. No automatic external score is invented.

A report containing sensitive material should be redacted at source and never committed. The validator is **not** a secret scanner or privacy filter.

## Advisory gate

- A confirmed high or critical unresolved finding produces `hold`.
- A blocked/unchecked coverage area, an authorized asset with no `checked` row, a suspected or observation finding rated high/critical/unknown, a confirmed finding of unknown severity, or a listed limitation produces `insufficient-evidence` (unless already on hold).
- The output lists every unresolved confirmed or suspected finding in `unresolved_findings`, including medium and low ones that do not change the decision.
- Otherwise the result is `candidate-for-human-review`. This is not approval: human review of scope, required controls, evidence, business impact and release policy remains mandatory.

The gate is a default preview policy. An organization can adopt stricter policy, not weaken it silently. Resolved issues still require evidence and retesting. Organizational exceptions must be explicitly recorded with justification, ownership and expiration; the preview CLI has no exception bypass.

Run the fixture for an example:

```sh
python3 tools/validate.py report tests/fixtures/example-report.json
python3 tools/validate.py gate tests/fixtures/example-report.json
```

The example is deliberately fictional. It is expected to produce insufficient evidence, not a clean result.

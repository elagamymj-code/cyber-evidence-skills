# Comparative research and product direction

Research snapshot: 2026-12-22. Public repository READMEs, published catalogs and methodology descriptions were inspected. This is a purposeful sample of substantial and complementary alternatives, not an exhaustive search of every repository or independent benchmark. Repository capabilities below are documented claims, not results of executing those projects.

## Comparative analysis

| Reference | Documented strengths | What this project takes as a design principle | Differentiation to pursue |
| --- | --- | --- | --- |
| [Trail of Bits Skills](https://github.com/trailofbits/skills) | Deep auditing context, review of changes, evidence-oriented false-positive checks, and specialist workflows. | Require context, counterevidence and explicit review scope. | Carry one evidence contract through incident response, cloud, AI and remediation; do not claim Trail of Bits lacks those capabilities outside the reviewed catalog. |
| [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | Multi-stage code audit, verification by separate reviewers, machine-readable findings, and benchmarking infrastructure. | Require traceable findings and distinguish actual separate validation from self-review. | A modular defensive library with offline dependency-free validation and explicit coverage/approval gates; not a competitor benchmark. |
| [OWASP Secure Agent Playbook](https://github.com/OWASP/secure-agent-playbook) | App/code security, AI and agent reviews, MCP review, standards mappings, structured findings. | Explicit control coverage and verified standard references. | Emphasize end-to-end finding lifecycle, evidence consistency checks, operational response and recovery. |
| [Bri Russell Cybersecurity Skills](https://github.com/briiirussell/cybersecurity-skills) | Broad agent skills for security practitioners and developers, with cross-platform packaging and operational playbooks. | Write usable, self-contained procedures and emphasize clear handoffs. | Keep execution low-side-effect by default and document review-vs-action boundaries. |
| [D4rkDr4gon Security Agent Skills](https://github.com/D4rkDr4gon/security-agent-skills) | Defensive operations and incident/forensic workflows, hardening, vulnerability management and application security. | Preserve evidence, sanitize indicators, and use environment-specific policy. | Connect findings to a shared machine-readable contract, and explicitly gate incomplete review coverage. |
| [Howard Hsieh Agent Security Skills](https://github.com/howardhsieh/agent-security-skills) | Agent configuration grading, pre-install audit, runtime guard hooks, skill integrity/drift and CI/SARIF support. | Treat the skills themselves as a supply-chain surface. | Prioritize a low-side-effect advisory pack (no hooks or automatic execution), with hash integrity for the pack and separate AI/MCP review skills. |
| [NISTALTALSON Claude Security Skills](https://github.com/NISTALTALSON/claude-security-skills) | Curated combination of Cloudflare, OWASP, and Trail of Bits around audit, remediation, and patch validation; retains upstream notices. | Treat patch closure as an explicit security task. | This is a close competitor: build independent original procedures with a shared report validator and add operational/AI-adoption coverage rather than claiming the audit-to-fix idea is novel. |
| [groundfeel SecuritySkills](https://github.com/groundfeel/securityskills) (a fork of UnitOneAI/SecuritySkills) | Framework-grounded skills, checks against fabricated control numbers, injection-aware design and cross-host instructions. | Require valid references and untrusted-input boundaries. | A specific inter-field contract for evidence, status and remediation; behavioral efficacy still needs comparative testing. |

The gap is **integration and verifiability**, not a claim that any one feature has never existed. These areas are already addressed by various competitors individually. The hypothesis is that combining them with a consistent report contract and low-side-effect workflows creates a useful alternative.

## Gaps and responses

| Gap/risk in the ecosystem | v0.1 response | Remaining validation |
| --- | --- | --- |
| Hallucinated or weakly supported findings | Explicit status/severity/confidence; direct evidence required for confirmed findings; no fabricated citations. | Compare against independently labeled real-world cases; validate evidence truth, not just fields. |
| Fix approved without demonstrating original failure is closed | Dedicated patch-verification skill; report validator requires original/fix evidence and passed verification for resolved. | Real regression tests on authorized fixtures. |
| Audits hide incomplete coverage | Coverage states, per-asset coverage requirement and advisory hold/insufficient-evidence decisions. | Define domain-specific required control sets for larger audits. |
| Skill/plugin and MCP trust risks | Separate pre-install skill review; no execution of unknown content; SHA-256 integrity manifest. | Actual signed release provenance, policy enforcement and independent tamper verification. |
| Weak links between AppSec, AI security and SOC | Specialist handoffs; consistent output fields; incident, detections, data and recovery workflows. | Measure handoff success across assistants and multi-stage assessments. |
| Invented CVE/EPSS/CVSS values | Require authoritative references and source date; unknown is allowed. | Implement opt-in verified source adapters as separate projects after security review. |
| Tool output treated as authority | Explicit untrusted-data rule in all skills; no auto-running hooks. | Isolated behavioral evaluations on multiple hosts; host-level privilege enforcement. |
| Agent claims independent review or test execution | Verification state and independence fields; inconsistent claims rejected. | Independent reviewers and evidence attestation beyond self-report. |
| Fragile installation or updates | Plain, portable skill format; catalog checks and integrity manifest; no unreviewed installer. | Run host-specific installation/activation tests before adding marketplace packaging. |

## Standards and authoritative resources

- [Agent Skills specification](https://agentskills.io/specification) — portable skill folder metadata.
- [OWASP ASVS](https://asvs.owasp.org/) — versioned application security verification requirements; confirm exact requirement numbers before use.
- [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) — software development security practices.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — incident response in cybersecurity risk management.
- [FIRST CVSS v4.0](https://www.first.org/cvss/v4.0/) — severity characterization; distinguish base scores from local risk.
- [FIRST EPSS](https://www.first.org/epss/) — exploitation likelihood estimates; verify date and avoid conflating probability with impact.
- [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) — known exploited vulnerabilities; verify live membership with an authoritative source when relevant. Direct retrieval of this page was unavailable during research, so no live KEV values are included.
- [SLSA](https://slsa.dev/) — artifact/supply-chain integrity and provenance.
- [OWASP GenAI Security](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM/AI security risks.
- [OWASP Agentic Skills Top 10](https://owasp.github.io/www-project-agentic-skills-top-10/) — emerging agent skill security risk guidance. At research time v1 was still in public review; do not treat it as a finalized compliance standard.

## Priority roadmap

1. **v0.1**: original self-contained skills, catalog, report contract, local validator, integrity manifest, offline tests, CI definition, explicit evaluation limitations.
2. **v0.2**: curated safe synthetic behavioral eval corpus; run independently across two or more supported assistants; log model/version, prompts, exact outputs and human adjudication. Publish failure cases along with results.
3. **v0.3**: verify installation/activation on real hosts, then add minimal host-specific marketplace metadata and versioned release packaging. Add signed tags or attestations after setting up a trusted release identity.
4. **v0.4**: opt-in, least-privilege adapters for trusted advisory sources and report exporters (e.g., SARIF); no automatic scanning or live changes.
5. **v1.0**: public reproducible evaluation suite, documented update cadence, security policy/maintainer contact, stable report contract and independent review.

No third-party source files were incorporated. Research references are hyperlinks; source licenses remain applicable to the upstream projects. The repository's own terms are in COPYRIGHT.md.

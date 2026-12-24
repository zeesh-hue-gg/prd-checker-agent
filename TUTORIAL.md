# Recreate PRISM: step-by-step agent tutorial

This tutorial is designed for a BSSE student starting from an empty folder.

## 1. Define the agent persona
Give the agent a narrow professional role: **Senior Product Manager + Product Operations reviewer**. Its job is not to approve an idea automatically. It must distinguish:
- **Verification**: Is the PRD complete, clear, testable, measurable, and internally consistent?
- **Validation**: Does the PRD explain a real customer problem and connect proposed solutions to customer and business value?

Explicitly tell the model not to treat a written PRD as proof of product-market fit. It can assess the strength of evidence and identify what research is missing.

## 2. Define the review rules
Use a checklist of nine core sections:
1. Problem Statement
2. Target Personas
3. User Stories
4. Functional Scope
5. Out of Scope
6. Success Metrics/KPIs
7. Dependencies
8. Risks
9. Rollout Plan

Then inspect edge cases, complete user journeys, contradictory claims, vague terms, measurable baselines/targets, acceptance criteria, and feature-to-value traceability.

## 3. Create a scoring rubric
Score each dimension from 0–5:
- 0: absent or unusable
- 1: mostly missing; unsupported assertions
- 2: present but materially vague or incomplete
- 3: usable draft; important gaps remain
- 4: clear and mostly testable; minor gaps
- 5: precise, evidenced, measurable, testable, and consistent

Dimensions: problem clarity, customer alignment, business value, completeness, requirements clarity, acceptance criteria, metrics quality, consistency, delivery readiness.

The application averages the nine dimension scores. Verdict:
- >= 4.0 with no critical finding: Ready for Engineering Handoff
- 2.8–3.99, or a critical finding: Needs Product Refinement
- < 2.8: Major Gaps / Re-scope Required

This is a decision aid, not a statistically validated PMF score. Product-market fit needs real customer behavior, retention, willingness-to-pay, and market evidence.

## 4. Define a structured output
Require JSON with:
- readiness verdict and executive summary
- overall and dimension scores
- section-by-section checklist
- feature → pain point → business objective mapping
- findings with severity, location, evidence, impact, fix, and suggested rewrite
- assumptions/unknowns, strengths, and top priorities

Structured output makes results easier to render, compare across model providers, and export.

## 5. Handle edge cases
The implementation:
- rejects extremely short input;
- accepts `.txt` and `.md` uploads or pasted text;
- truncates very long PRDs to a safe initial limit (60,000 characters);
- runs deterministic keyword checks as hints, not final truth;
- asks the model to say "Not found" for absent sections;
- parses JSON and reports malformed provider output;
- reads API keys from environment variables, never source code;
- warns that the PRD is sent to the selected provider.

Before production, add PDF/DOCX extraction, authentication, rate limiting, audit logs, PII redaction, prompt-injection defenses, and provider-specific privacy review.

## 6. Build and run
1. Install Python 3.10+.
2. Create a folder named `prd-assessment-agent`.
3. Create a virtual environment: `python -m venv .venv`.
4. Activate it (`.venv\Scripts\activate` on Windows; `source .venv/bin/activate` on macOS/Linux).
5. Add `requirements.txt`, `.env.example`, `.gitignore`, and the `app/` files from this project.
6. Install: `pip install -r requirements.txt`.
7. Copy `.env.example` to `.env`; add one or more API keys.
8. Start: `streamlit run app/main.py`.
9. Select a provider, paste or upload a PRD, and click Assess PRD.
10. Download the JSON report and inspect evidence for every high-severity finding.

## 7. Testing and iteration log

### Test fixture
Use `samples/flawed_prd.md`. It intentionally contains:
- vague claims ("seamless", "fast", "intuitive");
- vanity metric ("number of app opens") with no baseline or target;
- vague user stories without acceptance criteria;
- scope creep (AI assistant, social feed, gamification, analytics dashboard);
- no explicit Out of Scope section;
- an MVP delivery promise that may conflict with the feature list;
- weak persona/problem-to-feature traceability.

### Expected findings
A competent run should identify:
- missing Out of Scope boundaries;
- non-measurable success metric and missing baseline/target;
- vague onboarding/performance language;
- missing acceptance criteria and edge cases;
- feature creep and MVP/timeline risk;
- weak connection between some features and the primary pain point;
- unknowns requiring customer research rather than fabricated claims.

### Iteration log (reproducible protocol)
| Iteration | Test | Observe | Instruction refinement |
|---|---|---|---|
| 1 | Run flawed PRD once | Models may over-credit headings and accept vanity metrics | Require metric baseline, target, timeframe, segment, and source |
| 2 | Review feature map | Some models may map every feature to a generic benefit | Require a distinct user pain and business objective per feature; allow "Unmapped" |
| 3 | Inspect vague stories | Stories may be treated as complete without testable outcomes | Require Given/When/Then or equivalent acceptance criteria |
| 4 | Check contradictions | Timeline conflicts can be missed when spread across sections | Explicitly compare feature volume, MVP date, dependencies, and team capacity |
| 5 | Re-run all three providers | Output schemas and strictness may differ | Keep the same rubric/schema, validate JSON, and manually compare evidence quality |

Record actual provider, model name, date, and observed misses when you execute these tests. Do not claim a test was run if it was not run. The table above is the planned test protocol and expected refinement log, not fabricated experimental results.

## 8. Publish to GitHub
1. Create a new empty repository in your GitHub account.
2. In the project folder run:
   `git init`
   `git add .`
   `git commit -m "Build PRD assessment agent"`
   `git branch -M main`
   `git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git`
   `git push -u origin main`
3. Add API keys as local environment variables or repository secrets for deployment. Never commit `.env`.
4. If you want someone to collaborate, invite them through GitHub repository settings with the minimum required role. Do not share your GitHub password or token.

## 9. Suggested 3–5 minute walkthrough
- 0:00–0:30 — Explain the problem and PRISM's validate/verify split.
- 0:30–1:15 — Show provider selection and paste the sample PRD.
- 1:15–2:30 — Run assessment; inspect verdict, section checklist, and scores.
- 2:30–3:45 — Open findings for scope creep, vanity metrics, and vague stories; show suggested rewrites.
- 3:45–4:30 — Download JSON and explain repeatability / limitations.

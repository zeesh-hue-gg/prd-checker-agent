import json
import os
import re
from typing import Any

READY_MIN = 3.8
REFINE_MIN = 2.3

DEFAULT_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "openai": "gpt-4.1-mini",
    "claude": "claude-3-7-sonnet-latest",
}

MODEL_ENV = {
    "gemini": "GEMINI_MODEL",
    "openai": "OPENAI_MODEL",
    "claude": "ANTHROPIC_MODEL",
}

VERIFICATION_KEYS = [
    "completeness",
    "requirements_clarity",
    "acceptance_criteria",
    "metrics_quality",
    "consistency",
    "delivery_readiness",
]

VALIDATION_KEYS = [
    "problem_clarity",
    "customer_alignment",
    "business_value",
]

SCORE_KEYS = VALIDATION_KEYS + VERIFICATION_KEYS

# Weights let core clarity & scope carry slightly more weight than minor polish items
DIMENSION_WEIGHTS = {
    "problem_clarity": 1.15,
    "customer_alignment": 1.0,
    "business_value": 1.0,
    "completeness": 1.0,
    "requirements_clarity": 1.15,
    "acceptance_criteria": 0.95,
    "metrics_quality": 0.85,
    "consistency": 1.0,
    "delivery_readiness": 0.9,
}

SYSTEM_PROMPT = """
You are PRISM, a practical, constructive Senior Product Manager and Product Operations reviewer.
Assess a PRD fairly across BOTH:
A) VERIFICATION: clarity, structure, testability, acceptance criteria, measurable metrics, dependencies, risks, rollout, and internal consistency.
B) VALIDATION: clarity of the user problem and target users, problem-solution fit, business/user value, and realistic execution path.

Calibrate your expectations to the maturity and scale of the PRD:
- Do not penalize early drafts, MVPs, or concise PRDs for omitting enterprise-scale processes unless the PRD claims enterprise readiness.
- Distinguish genuine blockers/ambiguities from minor phrasing or reasonable draft assumptions.
- Never invent customer research, metrics, or market numbers. Cite exact section headings, short quotes, or feature names. If a section is absent, mark it Missing or Partial fairly based on actual content (not just exact heading text).

Scoring scale (integers 0-5 for each dimension):
- 0: Completely missing or unusable for the stated goal.
- 1: Very vague or minimal; major gaps block clarity.
- 2: Rough/partial; core idea is visible, but key details or consistency are lacking.
- 3: Solid working draft; understandable and mostly consistent, with room to sharpen specifics.
- 4: Clear, well-structured, and actionable with only minor polish or edge cases to refine.
- 5: Thorough, crisp, testable, and internally consistent throughout.

Aim for balanced, realistic scores: a clear, workable draft with minor gaps should generally land around 3.0-3.8, not 1.x.
Every finding must include severity (critical/high/medium/low), category, location, evidence, why_it_matters, recommended_fix, and suggested_rewrite. Reserve "critical" for true blockers, contradictions, or high-risk blind spots.

Return ONLY valid JSON matching the exact schema requested. Do not include markdown fences or text outside JSON.
"""

SCHEMA = {
    "readiness_verdict": "Ready for Engineering Handoff | Needs Product Refinement | Major Gaps / Re-scope Required",
    "executive_summary": "string",
    "overall_score": 0,
    "dimension_scores": {
        "problem_clarity": 0,
        "customer_alignment": 0,
        "business_value": 0,
        "completeness": 0,
        "requirements_clarity": 0,
        "acceptance_criteria": 0,
        "metrics_quality": 0,
        "consistency": 0,
        "delivery_readiness": 0,
    },
    "section_checklist": [
        {"section": "string", "status": "Present | Partial | Missing", "comment": "string"}
    ],
    "feature_value_map": [
        {
            "feature": "string",
            "user_pain": "string",
            "business_objective": "string",
            "assessment": "Aligned | Weakly aligned | Unmapped",
            "rationale": "string",
        }
    ],
    "findings": [
        {
            "id": "F1",
            "severity": "critical | high | medium | low",
            "category": "string",
            "location": "string",
            "evidence": "string",
            "why_it_matters": "string",
            "recommended_fix": "string",
            "suggested_rewrite": "string",
        }
    ],
    "quick_wins": ["string"],
    "assumptions_and_unknowns": ["string"],
    "top_priorities": ["string"],
    "strengths": ["string"],
}

REQUIRED_SECTIONS = [
    "Problem Statement",
    "Target Personas",
    "User Stories",
    "Functional Scope",
    "Out of Scope",
    "Success Metrics",
    "Dependencies",
    "Risks",
    "Rollout Plan",
]

VAGUE_TERMS = [
    "seamless",
    "intuitive",
    "fast",
    "easy to use",
    "robust",
    "etc.",
    "user-friendly",
    "increase engagement",
]


def get_model(provider: str) -> str:
    p = (provider or "").lower()
    env_var = MODEL_ENV.get(p)
    if env_var:
        val = os.getenv(env_var, "").strip()
        if val:
            return val
    return DEFAULT_MODELS.get(p, DEFAULT_MODELS["gemini"])


def deterministic_scan(prd: str) -> dict[str, Any]:
    lower = prd.lower()
    missing = [s for s in REQUIRED_SECTIONS if s.lower() not in lower]
    vague = [
        term for term in VAGUE_TERMS if re.search(r"\b" + re.escape(term) + r"\b", lower)
    ]
    return {
        "potentially_unmatched_headings": missing,
        "vague_terms_detected": vague,
        "word_count": len(prd.split()),
    }


def build_user_prompt(prd: str, scan: dict) -> str:
    return f"""Evaluate this PRD fairly and constructively. Use deterministic scan hints only
as clues—verify meaning in the text rather than penalizing synonyms or short drafts.

DETERMINISTIC SCAN:
{json.dumps(scan, ensure_ascii=False)}

PRD TEXT:
--- BEGIN PRD ---
{prd[:60000]}
--- END PRD ---

Return ONLY JSON matching this exact schema shape:
{json.dumps(SCHEMA, ensure_ascii=False)}
"""


def _extract_json(text: str) -> dict:
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Provider did not return a JSON object.")
    return json.loads(text[start : end + 1])


def call_provider(provider: str, prompt: str) -> str:
    provider = (provider or "").lower()
    model = get_model(provider)

    if provider == "openai":
        from openai import OpenAI

        if not os.environ.get("OPENAI_API_KEY"):
            raise ValueError("Set OPENAI_API_KEY.")
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content

    if provider == "claude":
        import anthropic

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise ValueError("Set ANTHROPIC_API_KEY.")
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        msg = client.messages.create(
            model=model,
            max_tokens=7000,
            temperature=0.3,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(
            x.text for x in msg.content if getattr(x, "type", "") == "text"
        )

    if provider == "gemini":
        from google import genai

        if not os.environ.get("GOOGLE_API_KEY"):
            raise ValueError("Set GOOGLE_API_KEY.")
        client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.3,
                "response_mime_type": "application/json",
            },
        )
        return response.text

    raise ValueError("Choose Gemini, OpenAI, or Claude.")


def _group_avg(scores_dict: dict[str, Any], keys: list[str]) -> float:
    if not keys:
        return 0.0
    total = 0.0
    for k in keys:
        try:
            val = max(0.0, min(5.0, float(scores_dict.get(k, 0.0))))
        except (TypeError, ValueError):
            val = 0.0
        total += val
    return round(total / len(keys), 2)


def _compute_weighted_score(scores_dict: dict[str, Any]) -> float:
    weighted_sum = 0.0
    total_weight = 0.0
    for key in SCORE_KEYS:
        raw = scores_dict.get(key, 2.5)
        try:
            val = max(0.0, min(5.0, float(raw)))
        except (TypeError, ValueError):
            val = 2.5
        weight = DIMENSION_WEIGHTS.get(key, 1.0)
        weighted_sum += val * weight
        total_weight += weight
    return round(weighted_sum / total_weight, 2) if total_weight else 0.0


def assess_prd(prd: str, provider: str) -> dict:
    if not prd or len(prd.strip()) < 80:
        raise ValueError("Please provide a PRD with at least 80 characters.")
    scan = deterministic_scan(prd)
    report = _extract_json(call_provider(provider, build_user_prompt(prd, scan)))

    scores = report.get("dimension_scores") or {}
    weighted_avg = _compute_weighted_score(scores)
    report["overall_score"] = weighted_avg
    report["verification_score"] = _group_avg(scores, VERIFICATION_KEYS)
    report["validation_score"] = _group_avg(scores, VALIDATION_KEYS)

    if not isinstance(report.get("quick_wins"), list):
        report["quick_wins"] = []

    critical_count = sum(
        1 for f in (report.get("findings") or []) if f.get("severity") == "critical"
    )

    # Allow handoff if overall score >= READY_MIN and at most 1 critical blocker
    if weighted_avg >= READY_MIN and critical_count <= 1:
        verdict = "Ready for Engineering Handoff"
    elif weighted_avg >= REFINE_MIN:
        verdict = "Needs Product Refinement"
    else:
        verdict = "Major Gaps / Re-scope Required"

    report["readiness_verdict"] = verdict
    report["deterministic_scan"] = scan
    return report
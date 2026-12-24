import html
import json
import math
import os
import threading
import time

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from agent import (
    MODEL_ENV,
    READY_MIN,
    REFINE_MIN,
    SCORE_KEYS,
    VALIDATION_KEYS,
    VERIFICATION_KEYS,
    assess_prd,
    get_model,
)
from fx import CHECK_SVG, FX_CSS, FX_JS, HERO_SVG, LOGO_SVG, NAV_LABELS, parity_css

load_dotenv()

st.set_page_config(
    page_title="PRISM PRD Assessment",
    page_icon="◭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

INK, MUTED = "#E9ECFF", "#9AA3C7"
PERI, SEAFOAM = "#8A93FF", "#35D0BA"  # the two tones
GOOD, WARN, BAD = SEAFOAM, "#F6B94A", "#F2545B"
SEV_COLOR = {"critical": "#F2545B", "high": "#FB923C", "medium": "#F6B94A", "low": "#35D0BA"}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SHORT = {
    "problem_clarity": "Problem",
    "customer_alignment": "Customer",
    "business_value": "Value",
    "completeness": "Complete",
    "requirements_clarity": "Reqs",
    "acceptance_criteria": "Accept.",
    "metrics_quality": "Metrics",
    "consistency": "Consistent",
    "delivery_readiness": "Delivery",
}
STEPS = [
    "Reading the document",
    "Scanning structure and vague wording",
    "Verifying requirements and metrics",
    "Validating problem and value",
    "Scoring nine dimensions",
    "Writing findings and rewrites",
]

SAMPLE_PRD = """# Problem Statement
Hostel students at our campus struggle to order meals after 9 PM because the mess closes and nearby vendors do not deliver inside hostel premises.

# Target Personas
- Hostel resident (18-24), orders late-night food 2-3 times a week
- Hostel warden, needs visibility of who enters the premises
- Vendor owner, wants more evening orders

# User Stories
- As a student, I want to order food from approved vendors so that I get meals delivered to my hostel gate.
- As a warden, I want to see active delivery requests so that I can control gate access.

# Functional Scope
Menu browsing, cart and checkout, order tracking, vendor dashboard, easy to use admin panel etc.

# Out of Scope
Payments via credit card, rider route optimization.

# Success Metrics
Increase engagement among students. 500 orders in the first month.

# Risks
Vendors may not adopt the platform.
"""


# ───────────────────────────── helpers ─────────────────────────────
def esc(x) -> str:
    s = html.escape(str(x if x is not None else ""))
    # <br> instead of newlines (blank lines would break the HTML block); &#36; stops $...$ turning into math
    return s.replace("\r", "").replace("\n", "<br>").replace("$", "&#36;")


def fnum(x, default: float = 0.0) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def html_block(*parts: str) -> None:
    st.markdown("".join(p.strip() for p in parts), unsafe_allow_html=True)


def score_color(s: float) -> str:
    return GOOD if s >= READY_MIN else WARN if s >= REFINE_MIN else BAD


def grade_word(s: float) -> str:
    return "Strong" if s >= READY_MIN else "Developing" if s >= REFINE_MIN else "At risk"


def pill(text: str, color: str) -> str:
    return f'<span class="pill" style="color:{color};background:{color}1f;border-color:{color}66">{esc(text)}</span>'


def status_pill(status: str) -> str:
    s = (status or "").lower()
    return pill("Present", GOOD) if s == "present" else pill("Partial", WARN) if s == "partial" else pill("Missing", BAD)


def align_pill(a: str) -> str:
    s = (a or "").lower()
    if "weak" in s or "partial" in s:
        return pill("Weakly aligned", WARN)
    return pill("Aligned", GOOD) if s.strip() == "aligned" else pill("Unmapped", BAD)


def cnt(value, kind: str = "2", prev=None) -> str:
    """Animated number. kind: '2' = two decimals, '1' = one decimal, 'i' = integer. Counts up or down from prev."""
    k = {"2": 100, "1": 10, "i": 1}[kind]
    cls = {"2": "cnt", "1": "cnt1", "i": "cnti"}[kind]
    to = round(fnum(value) * k)
    fr = round(fnum(prev) * k) if prev is not None else 0
    return f'<span class="{cls}" style="--to:{to};--from:{fr}"></span>'


def delta_pill(cur: float, prev) -> str:
    if prev is None:
        return ""
    d = cur - prev
    if abs(d) < 0.005:
        return f'<span class="delta" style="--c:{MUTED}">No change since last run</span>'
    up = d > 0
    return f'<span class="delta" style="--c:{GOOD if up else BAD}">{"▲" if up else "▼"} {d:+.2f} since last run</span>'


def sec(title: str, note: str = "", lead: str = "") -> str:
    n = f'<span class="sec-n">{esc(note)}</span>' if note else ""
    return f'{lead}<div class="sec"><span class="sec-t">{esc(title)}</span><span class="rule"></span>{n}</div>'


def panel(title: str, body: str, tilt: bool = True) -> str:
    t = " tilt" if tilt else ""
    return f'<div class="panel{t}"><div class="panel-t">{esc(title)}</div>{body}</div>'


def ilist(items, kind: str) -> str:
    li = "".join(f"<li><div>{esc(i)}</div></li>" for i in items or []) or '<li class="empty"><div>Nothing returned.</div></li>'
    return f'<ul class="ilist {kind}">{li}</ul>'


def segs(v: float, color: str) -> str:
    cells = "".join(
        f'<span class="seg"><i style="width:{max(0.0, min(1.0, v - i)) * 100:.0f}%;background:{color}"></i></span>'
        for i in range(5)
    )
    return f'<div class="segs">{cells}</div>'


def kpi(label: str, value_html: str, sub: str = "", color: str = INK, extra: str = "") -> str:
    return (
        f'<div class="kpi tilt"><div class="lbl">{esc(label)}</div>'
        f'<div class="v" style="color:{color}">{value_html}</div><div class="s">{esc(sub)}</div>{extra}</div>'
    )


def table(heads: list, rows: list) -> str:
    th = "".join(f"<th>{esc(h)}</th>" for h in heads)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    if not rows:
        tr = f'<tr><td colspan="{len(heads)}" style="color:{MUTED}">Nothing returned.</td></tr>'
    return (
        '<div class="tblwrap elastic"><div class="el-in">'
        f'<table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>'
    )


def scale_html(score: float) -> str:
    pos = lambda v: f"{v / 5 * 100:.2f}%"
    ticks = "".join(
        f'<span style="left:{pos(v)}">{lab}</span>'
        for v, lab in [(0, "0"), (REFINE_MIN, f"{REFINE_MIN}"), (READY_MIN, f"{READY_MIN}"), (5, "5")]
    )
    return (
        '<div class="scale"><div class="zones">'
        f'<i style="flex:{REFINE_MIN};background:{BAD}66"></i>'
        f'<i style="flex:{READY_MIN - REFINE_MIN};background:{WARN}66"></i>'
        f'<i style="flex:{5 - READY_MIN};background:{GOOD}66"></i></div>'
        f'<div class="pin" style="left:{pos(score)}"></div><div class="ticks">{ticks}</div></div>'
    )


def score_group(title: str, sub: str, keys: list, scores: dict, prev_scores: dict, tone: str) -> str:
    avg = sum(fnum(scores.get(k)) for k in keys) / len(keys)
    pavg = (sum(fnum(prev_scores.get(k)) for k in keys) / len(keys)) if prev_scores else None
    rows = ""
    for k in keys:
        v = fnum(scores.get(k))
        c = score_color(v)
        pv = prev_scores.get(k) if prev_scores else None
        rows += (
            f'<div class="srow"><div>{esc(k.replace("_", " ").title())}</div>{segs(v, c)}'
            f'<div class="n" style="color:{c}">{cnt(v, "1", pv)}</div></div>'
        )
    return (
        f'<div class="panel tilt" style="border-top:3px solid {tone}"><div class="ghead"><div><b>{esc(title)}</b><span>{esc(sub)}</span></div>'
        f'<em style="color:{score_color(avg)}">{cnt(avg, "2", pavg)}</em></div>{rows}</div>'
    )


def radar_svg(scores: dict) -> str:
    n, cx, cy, r = len(SCORE_KEYS), 190, 152, 102
    ang = lambda i: -math.pi / 2 + 2 * math.pi * i / n
    pt = lambda i, rad: (cx + rad * math.cos(ang(i)), cy + rad * math.sin(ang(i)))
    poly = lambda rad: " ".join(f"{pt(i, rad)[0]:.1f},{pt(i, rad)[1]:.1f}" for i in range(n))
    o = ['<svg viewBox="0 0 380 304" width="100%" style="display:block;margin:auto;max-width:460px;font-family:DM Sans,sans-serif">']
    for lvl in range(1, 6):
        o.append(f'<polygon points="{poly(r * lvl / 5)}" fill="none" stroke="rgba(255,255,255,.14)" stroke-width="1"/>')
    o.append(f'<polygon points="{poly(r * READY_MIN / 5)}" fill="none" stroke="{WARN}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    for i, k in enumerate(SCORE_KEYS):
        x, y = pt(i, r)
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="rgba(255,255,255,.1)"/>')
        lx, ly = pt(i, r + 18)
        c = math.cos(ang(i))
        anchor = "start" if c > 0.3 else "end" if c < -0.3 else "middle"
        o.append(f'<text x="{lx:.1f}" y="{ly + 4:.1f}" font-size="11.5" fill="#B5BCDD" text-anchor="{anchor}">{SHORT[k]}</text>')
    data = [pt(i, r * max(0.0, min(5.0, fnum(scores.get(k)))) / 5) for i, k in enumerate(SCORE_KEYS)]
    o.append('<g class="radar-poly">')
    o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in data)}" fill="{PERI}40" stroke="{PERI}" stroke-width="2" stroke-linejoin="round"/>')
    for x, y in data:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{SEAFOAM}" stroke="#0B1026" stroke-width="1.4"/>')
    o.append("</g></svg>")
    return "".join(o)


def finding_html(f: dict) -> str:
    sev = str(f.get("severity", "medium")).lower()
    c = SEV_COLOR.get(sev, WARN)
    opened = " open" if sev in ("critical", "high") else ""
    rewrite = ""
    if f.get("suggested_rewrite"):
        rewrite = f'<div class="rw"><div class="lbl">Suggested wording</div><div class="txt">{esc(f["suggested_rewrite"])}</div></div>'
    return (
        f'<details class="find" style="--c:{c}"{opened}><summary>'
        f'<span class="fid">{esc(f.get("id"))}</span>{pill(sev.title(), c)}'
        f'<span class="fcat">{esc(f.get("category"))}</span><span class="floc">{esc(f.get("location", "General"))}</span></summary>'
        '<div class="fbody"><div class="fgrid">'
        f'<div><div class="lbl">Evidence</div><div class="txt quote">{esc(f.get("evidence"))}</div></div>'
        f'<div><div class="lbl">Why it matters</div><div class="txt">{esc(f.get("why_it_matters"))}</div></div></div>'
        f'<div style="margin-top:16px"><div class="lbl">Recommended fix</div><div class="txt">{esc(f.get("recommended_fix"))}</div></div>'
        f"{rewrite}</div></details>"
    )


def progress_html(p: float) -> str:
    idx = min(len(STEPS), int(p * len(STEPS)))
    items = "".join(
        f'<li class="{"done" if i < idx else "now" if i == idx else ""}"><i></i><span>{esc(s)}</span></li>'
        for i, s in enumerate(STEPS)
    )
    return (
        '<div class="prog"><div class="prog-top"><span class="lbl shine">PRISM is reviewing your PRD</span>'
        f'<span class="pct">{int(p * 100)}%</span></div>'
        f'<div class="pbar"><i style="width:{p * 100:.1f}%"></i></div><ul class="steps">{items}</ul></div>'
    )


def run_with_progress(prd: str, provider: str, slot) -> dict:
    """Runs the model call in a worker thread and animates a progress panel while it works."""
    box: dict = {}

    def work():
        try:
            box["report"] = assess_prd(prd, provider)
        except Exception as e:  # noqa: BLE001
            box["error"] = e

    t = threading.Thread(target=work, daemon=True)
    t.start()
    start = time.time()
    while t.is_alive():
        p = 0.94 * (1 - math.exp(-(time.time() - start) / 12))  # eases toward 94%, never claims "done" early
        slot.markdown(progress_html(p), unsafe_allow_html=True)
        time.sleep(0.25)
    if "report" in box:
        slot.markdown(progress_html(1.0), unsafe_allow_html=True)
        time.sleep(0.5)
    slot.empty()
    return box


def snapshot(r) -> dict | None:
    if not r:
        return None
    ds = r.get("dimension_scores") or {}
    return {
        "overall": fnum(r.get("overall_score")),
        "verification": fnum(r.get("verification_score")),
        "validation": fnum(r.get("validation_score")),
        "scores": {k: fnum(ds.get(k)) for k in SCORE_KEYS},
    }


def build_markdown_report(report: dict) -> str:
    overall = fnum(report.get("overall_score"))
    L = [
        "# PRISM PRD Assessment",
        "",
        f"**Verdict:** {report.get('readiness_verdict', 'N/A')}  ",
        f"**Overall score:** {overall:.2f} / 5 ({grade_word(overall)})  ",
        f"**Verification:** {fnum(report.get('verification_score')):.2f} / 5  ",
        f"**Validation:** {fnum(report.get('validation_score')):.2f} / 5",
        "",
        "## Executive summary",
        report.get("executive_summary", ""),
        "",
        "## Dimension scores",
        "| Dimension | Score | Rating |",
        "| --- | --- | --- |",
    ]
    for k, v in (report.get("dimension_scores") or {}).items():
        L.append(f"| {k.replace('_', ' ').title()} | {fnum(v):.2f} | {grade_word(fnum(v))} |")
    L += ["", "## Section checklist", "| Section | Status | Notes |", "| --- | --- | --- |"]
    for s in report.get("section_checklist") or []:
        L.append(f"| {s.get('section', '')} | {s.get('status', '')} | {s.get('comment', '')} |")
    L += ["", "## Feature map", "| Feature | User pain | Objective | Fit |", "| --- | --- | --- | --- |"]
    for r in report.get("feature_value_map") or []:
        L.append(f"| {r.get('feature', '')} | {r.get('user_pain', '')} | {r.get('business_objective', '')} | {r.get('assessment', '')} |")
    L += ["", "## Findings"]
    for f in report.get("findings") or []:
        L.append(f"### {f.get('id', '')} {str(f.get('severity', '')).upper()}: {f.get('category', '')} ({f.get('location', 'General')})")
        L.append(f"- **Evidence:** {f.get('evidence', '')}")
        L.append(f"- **Why it matters:** {f.get('why_it_matters', '')}")
        L.append(f"- **Recommended fix:** {f.get('recommended_fix', '')}")
        if f.get("suggested_rewrite"):
            L.append(f"- **Suggested wording:** {f['suggested_rewrite']}")
        L.append("")
    for title, key in [
        ("Quick wins", "quick_wins"),
        ("Top priorities", "top_priorities"),
        ("Strengths", "strengths"),
        ("Assumptions & unknowns", "assumptions_and_unknowns"),
    ]:
        L.append(f"## {title}")
        L += [f"- {i}" for i in report.get(key) or []]
        L.append("")
    return "\n".join(L)


# ───────────────────────────── page shell: theme, corner logo, hero ─────────────────────────────
try:  # behaviour CSS cannot do (mouse-follow tilt, elastic bounce); the app works without it
    with st.container(key="fxjs"):
        if hasattr(st, "iframe"):  # newer Streamlit
            st.iframe(FX_JS, height=1)
        else:
            components.html(FX_JS, height=0)
except Exception:  # noqa: BLE001
    pass


def words(text: str, outlined: str = "", shiny: str = "") -> str:
    out = []
    for i, w in enumerate(text.split()):
        cls = "w" + (" ol" if w.strip(".,") == outlined else "") + (" shine" if w.strip(".,") == shiny else "")
        out.append(f'<span class="{cls}" style="--i:{i}">{esc(w)}</span>')
    return " ".join(out)


html_block(
    FX_CSS,
    f'<div class="corner">{LOGO_SVG}<span class="wm">PRISM</span><span class="sub">PRD assessment agent</span></div>',
    '<div class="hero"><div>',
    f'<h1>{words("Know if your PRD is ready to build.", outlined="ready", shiny="build")}</h1>',
    "<p>PRISM reads a product requirements document through two lenses: verification (is it well built?) and "
    "validation (is it the right thing to build?). You get a scored, evidence-backed review and wording you can paste straight back in.</p></div>",
    f"<div>{HERO_SVG}</div></div>",
)

# ───────────────────────────── input ─────────────────────────────
if "prd_text" not in st.session_state:
    st.session_state["prd_text"] = ""


def _load_sample():
    st.session_state["prd_text"] = SAMPLE_PRD


html_block(sec("Submit your document"))
col_doc, col_set = st.columns([2.1, 1], gap="large")

with col_doc:
    with st.container(border=True):
        tab_paste, tab_upload = st.tabs(["Paste text", "Upload file"])
        with tab_upload:
            uploaded = st.file_uploader("Upload a PRD (.txt or .md)", type=["txt", "md"], label_visibility="collapsed")
            if uploaded is not None:
                sig = (uploaded.name, uploaded.size)
                if st.session_state.get("_upload_sig") != sig:
                    st.session_state["prd_text"] = uploaded.getvalue().decode("utf-8", errors="replace")
                    st.session_state["_upload_sig"] = sig
                st.success(f"Loaded {uploaded.name}. Open the Paste text tab to review or edit it.")
        with tab_paste:
            st.text_area(
                "PRD",
                key="prd_text",
                height=320,
                label_visibility="collapsed",
                placeholder="# Problem Statement\n...\n\n# Target Personas\n...",
            )
        _p = st.session_state["prd_text"]
        html_block(f'<div class="meta">{len(_p.split())} words and {len(_p)} characters</div>')

with col_set:
    with st.container(border=True):
        html_block('<div class="panel-t" style="margin:0">Review setup</div>')
        provider = st.selectbox("Model provider", ["Gemini", "OpenAI", "Claude"], index=0).lower()
        model_val = st.text_input("Model name", value=get_model(provider), key=f"model_{provider}")
        if model_val.strip():
            os.environ[MODEL_ENV[provider]] = model_val.strip()
        keys_html = "".join(
            f'<div class="keyrow"><div><span class="d" style="background:{GOOD if os.getenv(k) else "rgba(255,255,255,.2)"}"></span>{lab}</div>'
            f'<span class="r">{"Key found" if os.getenv(k) else "No key"}</span></div>'
            for lab, k in [("Gemini", "GOOGLE_API_KEY"), ("OpenAI", "OPENAI_API_KEY"), ("Claude", "ANTHROPIC_API_KEY")]
        )
        html_block(f"<div>{keys_html}</div>")
        run = st.button("Run assessment", type="primary")
        st.button("Load sample PRD", on_click=_load_sample)

prd = st.session_state["prd_text"]
progress_slot = st.empty()

if run:
    if not prd.strip():
        st.error("Upload or paste a PRD first.")
    else:
        previous = snapshot(st.session_state.get("report"))
        outcome = run_with_progress(prd, provider, progress_slot)
        if "error" in outcome:
            st.error(f"Assessment failed: {outcome['error']}")
        else:
            st.session_state["prev"] = previous
            st.session_state["report"] = outcome["report"]
            st.session_state["meta"] = {"provider": provider.title(), "model": get_model(provider), "words": len(prd.split())}
            st.session_state["run_id"] = st.session_state.get("run_id", 0) + 1
            st.session_state["just_done"] = True
            st.session_state["nav"] = NAV_LABELS[0]

report = st.session_state.get("report")

# ───────────────────────────── empty state ─────────────────────────────
if not report:
    html_block(sec("How it works"))
    c1, c2, c3 = st.columns(3, gap="large")
    for col, no, t, d in [
        (c1, "1", "Verify", "Structure, testability, metrics, consistency and delivery readiness, checked against what the text actually says."),
        (c2, "2", "Validate", "Problem clarity, customer fit, business value and a realistic path to execution."),
        (c3, "3", "Fix", "Findings ranked by severity, each with evidence and ready-to-paste replacement wording."),
    ]:
        with col:
            html_block(f'<div class="step tilt"><div class="no">{no}</div><b>{t}</b><span>{d}</span></div>')
    html_block('<div class="foot">PRISM checks product documents for quality and for value</div>')
    st.stop()

# ───────────────────────────── results ─────────────────────────────
nav = st.radio("Section", NAV_LABELS, key="nav", horizontal=True, label_visibility="collapsed")
if st.session_state.get("_nav_seen") != nav:
    st.session_state["_nav_seen"] = nav
    st.session_state["nav_tick"] = st.session_state.get("nav_tick", 0) + 1
tick_css = parity_css(st.session_state.get("run_id", 0), st.session_state["nav_tick"])

overall = fnum(report.get("overall_score"))
verif = fnum(report.get("verification_score"))
valid = fnum(report.get("validation_score"))
scores = report.get("dimension_scores") or {}
prev = st.session_state.get("prev") or {}
findings = sorted(report.get("findings") or [], key=lambda f: SEV_ORDER.get(str(f.get("severity", "")).lower(), 9))
counts = {s: sum(1 for f in findings if str(f.get("severity", "")).lower() == s) for s in SEV_ORDER}
vc = score_color(overall)
meta = st.session_state.get("meta") or {}
note = f"Reviewed with {meta.get('provider', '')} {meta.get('model', '')}, {meta.get('words', '')} words" if meta else ""

overlay = ""
if st.session_state.pop("just_done", False):
    overlay = (
        '<div class="donepop"><div class="donecard">'
        + CHECK_SVG.format(size="")
        + '<div class="dt">Assessment complete</div>'
        f'<div class="ds">{len(findings)} findings, overall score {overall:.2f} out of 5</div></div></div>'
    )

html_block(tick_css, overlay, sec("Assessment", note))

html_block(
    f'<div class="verdict tilt" style="--c:{vc}">',
    f'<div class="vscore"><div class="big">{cnt(overall, "2", prev.get("overall"))}<small>/ 5</small></div>'
    f'{pill(grade_word(overall), vc)}{delta_pill(overall, prev.get("overall"))}</div>',
    '<div class="vtext"><div class="lbl">Readiness verdict</div>',
    f'<div class="vh">{CHECK_SVG.format(size=" sm")}<span class="shine">{esc(report.get("readiness_verdict", "Assessment"))}</span></div>',
    f'<p>{esc(report.get("executive_summary", ""))}</p>{scale_html(overall)}</div></div>',
)

blocking = counts["critical"] + counts["high"]
html_block(
    '<div class="kpis">',
    kpi("Verification", cnt(verif, "2", prev.get("verification")), "Is it well built?", PERI, segs(verif, PERI)),
    kpi("Validation", cnt(valid, "2", prev.get("validation")), "Is it the right thing?", SEAFOAM, segs(valid, SEAFOAM)),
    kpi("Blocking issues", cnt(blocking, "i"), "critical plus high", BAD if counts["critical"] else WARN if counts["high"] else GOOD),
    kpi("Total findings", cnt(len(findings), "i"), "all severities"),
    "</div>",
)
html_block('<div class="sevline">' + "".join(pill(f"{counts[s]} {s}", SEV_COLOR[s]) for s in SEV_ORDER) + "</div>")

with st.container(key="stage"):
    if nav == "Summary":
        left, right = st.columns(2, gap="large")
        with left:
            html_block(panel("Top priorities", ilist(report.get("top_priorities"), "num")))
            html_block(panel("Quick wins", ilist(report.get("quick_wins"), "chk")))
        with right:
            html_block(panel("Strengths", ilist(report.get("strengths"), "dot")))
            html_block(panel("Assumptions and unknowns", ilist(report.get("assumptions_and_unknowns"), "qm")))

    elif nav == "Scorecard":
        a, b = st.columns([1.15, 1], gap="large")
        pscores = prev.get("scores")
        with a:
            html_block(score_group("Verification", "Is the PRD well built?", VERIFICATION_KEYS, scores, pscores, PERI))
            html_block(score_group("Validation", "Is it the right thing to build?", VALIDATION_KEYS, scores, pscores, SEAFOAM))
        with b:
            html_block(
                panel(
                    "Shape of the PRD",
                    radar_svg(scores) + f'<div class="meta" style="text-align:center">The dashed line marks the ready threshold, {READY_MIN}.</div>',
                )
            )
        scan = report.get("deterministic_scan") or {}
        if scan:
            unmatched = "".join(f'<span class="chip">{esc(x)}</span>' for x in scan.get("potentially_unmatched_headings") or []) or '<span class="meta">None</span>'
            vague = "".join(f'<span class="chip">{esc(x)}</span>' for x in scan.get("vague_terms_detected") or []) or '<span class="meta">None</span>'
            html_block(
                panel(
                    "Automated scan (hints only)",
                    f'<div class="lbl">Word count</div><div class="txt" style="margin-bottom:16px">{esc(scan.get("word_count"))}</div>'
                    f'<div class="lbl">Headings not matched literally</div><div style="margin:8px 0 16px">{unmatched}</div>'
                    f'<div class="lbl">Vague terms detected</div><div style="margin-top:8px">{vague}</div>',
                    tilt=False,
                )
            )

    elif nav == "Sections":
        rows = report.get("section_checklist") or []
        stat = lambda s: sum(1 for r in rows if str(r.get("status", "")).lower() == s)
        html_block(
            '<div class="kpis k3">',
            kpi("Present", cnt(stat("present"), "i"), "fully covered", GOOD),
            kpi("Partial", cnt(stat("partial"), "i"), "needs detail", WARN),
            kpi("Missing", cnt(stat("missing"), "i"), "not found", BAD),
            "</div>",
        )
        html_block(
            table(
                ["Section", "Status", "Comment"],
                [[f"<b>{esc(r.get('section'))}</b>", status_pill(r.get("status", "")), esc(r.get("comment"))] for r in rows],
            )
        )

    elif nav == "Feature map":
        html_block(
            table(
                ["Feature", "User pain", "Business objective", "Fit", "Rationale"],
                [
                    [
                        f"<b>{esc(r.get('feature'))}</b>",
                        esc(r.get("user_pain")),
                        esc(r.get("business_objective")),
                        align_pill(r.get("assessment", "")),
                        esc(r.get("rationale")),
                    ]
                    for r in (report.get("feature_value_map") or [])
                ],
            )
        )

    elif nav == "Findings":
        if not findings:
            st.success("No major findings returned. Review the assumptions and unknowns before sign-off.")
        else:
            pick = st.radio(
                "Severity",
                ["All"] + [s.title() for s in SEV_ORDER],
                horizontal=True,
                key="sev",
                label_visibility="collapsed",
            )
            shown = [f for f in findings if pick == "All" or str(f.get("severity", "")).lower() == pick.lower()]
            if shown:
                html_block(f'<div class="elastic fl"><div class="el-in">{"".join(finding_html(f) for f in shown)}</div></div>')
            else:
                st.info(f"No {pick.lower()} findings.")

    else:  # Export
        html_block(
            panel(
                "Take the review with you",
                '<div class="txt">Markdown is easy to attach to a ticket or a doc. JSON keeps every field for further processing.</div>',
                tilt=False,
            )
        )
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "Download report (Markdown)",
                build_markdown_report(report),
                file_name="prd_assessment_report.md",
                mime="text/markdown",
                type="primary",
            )
        with d2:
            st.download_button(
                "Download report (JSON)",
                json.dumps(report, indent=2),
                file_name="prd_assessment_report.json",
                mime="application/json",
            )
        with st.expander("Preview Markdown"):
            st.code(build_markdown_report(report), language="markdown")
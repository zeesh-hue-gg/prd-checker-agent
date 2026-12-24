"""PRISM visual layer.

One file holds the whole theme. It replaces add_fx_v2.py, cook.py, neon.py,
fix_tabs.py and uploader_style-v2.py, so do not run those scripts again.

Palette
  Midnight  #0B1026  base surfaces
  Periwinkle #8A93FF tone A  (verification, structure)
  Seafoam   #35D0BA  tone B  (validation, good scores)
  Signal pink #FF4FA0 the one odd colour, used ONLY for things you click to act
"""
from urllib.parse import quote

# ───────────────────────────── navigation icons ─────────────────────────────
NAV = [
    ("Summary", "<rect x='3' y='3' width='7' height='9' rx='1.5'/><rect x='14' y='3' width='7' height='5' rx='1.5'/><rect x='14' y='12' width='7' height='9' rx='1.5'/><rect x='3' y='16' width='7' height='5' rx='1.5'/>"),
    ("Scorecard", "<path d='M4 20V10M10 20V4M16 20v-8M22 20H2'/>"),
    ("Sections", "<path d='M9 6h11M9 12h11M9 18h11'/><path d='M3.5 6l1.5 1.5L7.5 4.5M3.5 12l1.5 1.5L7.5 10.5M3.5 18l1.5 1.5L7.5 16.5'/>"),
    ("Feature map", "<circle cx='6' cy='12' r='3'/><circle cx='18' cy='6' r='3'/><circle cx='18' cy='18' r='3'/><path d='M8.6 10.6l6.8-3.2M8.6 13.4l6.8 3.2'/>"),
    ("Findings", "<path d='M12 3l10 18H2z'/><path d='M12 10v5M12 18h.01'/>"),
    ("Export", "<path d='M12 3v12M7 10l5 5 5-5M4 21h16'/>"),
]
NAV_LABELS = [name for name, _ in NAV]


def _uri(svg: str) -> str:
    return "data:image/svg+xml;utf8," + quote(svg)


def _icon(inner: str) -> str:
    return _uri(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
        "stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>" + inner + "</svg>"
    )


_TRI = _uri("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><path d='M16 3 L30 28 H2 Z' fill='black'/></svg>")


def _nav_icons_css() -> str:
    css = []
    for i, (_, inner) in enumerate(NAV, start=1):
        url = _icon(inner)
        group = '.st-key-nav [role="radiogroup"]'
        # works whether Streamlit puts the label directly in the group or inside a wrapper
        css.append(
            f'{group}>label:nth-child({i})::before,{group}>div:nth-child({i}) label::before'
            f'{{-webkit-mask-image:url("{url}");mask-image:url("{url}")}}'
        )
    return "".join(css)


def _twins(name: str, body: str) -> str:
    """Two identical keyframes (nameA / nameB). Flipping between them restarts an animation."""
    return "".join(f"@keyframes {name}{s}{{{body}}}" for s in "AB")


_FAMS = (
    _twins("c", "from{--n:var(--from,0)}")
    + _twins("f", "from{transform:scaleX(0)}")
    + _twins("s", "from{left:0}")
    + _twins("r", "from{transform:scale(0);opacity:0}")
    + _twins(
        "u",
        "0%{clip-path:inset(0 50% 100% 50%);opacity:0;scale:.9}"
        "45%{opacity:1}"
        "100%{clip-path:inset(-60px -60px -90px -60px);scale:1}",
    )
)


def parity_css(run_tick: int, nav_tick: int) -> str:
    """Switches the animation names so numbers/bars replay on a new run and the stage unfolds on a new section."""
    r, n = "AB"[run_tick % 2], "AB"[nav_tick % 2]
    return f"<style>:root{{--ca:c{r};--fa:f{r};--sa:s{r};--ra:r{r};--ua:u{n}}}</style>"


# ───────────────────────────── the stylesheet ─────────────────────────────
_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=DM+Sans:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap');
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
@property --t{syntax:'<integer>';initial-value:0;inherits:false}
@property --w{syntax:'<integer>';initial-value:0;inherits:false}
@property --ang{syntax:'<angle>';initial-value:0deg;inherits:false}

:root{
 --bg:#0B1026;--ink:#E9ECFF;--muted:#9AA3C7;--line:rgba(255,255,255,.12);
 --a:#8A93FF;--b:#35D0BA;
 --act:#FF4FA0;--act-d:#A81D66;--act-ink:#1B0614;
 --good:#35D0BA;--warn:#F6B94A;--bad:#F2545B;
 --u:8px;--in:calc(var(--u)*2);--gap:calc(var(--u)*4);--pad:calc(var(--u)*4);--r:20px;
 --disp:'Bricolage Grotesque','Segoe UI',system-ui,sans-serif;
 --sans:'DM Sans',system-ui,sans-serif;
 --mono:'JetBrains Mono',ui-monospace,monospace;
 --spring:cubic-bezier(.34,1.56,.5,1);
}

/* ── base, chrome, constant spacing ── */
html{scroll-behavior:smooth}
.stApp{background:radial-gradient(900px 520px at 10% -6%,rgba(138,147,255,.24),transparent 60%),radial-gradient(800px 520px at 96% 12%,rgba(53,208,186,.15),transparent 60%),var(--bg);background-size:140% 140%,140% 140%,auto;animation:drift 24s ease-in-out infinite alternate;color:var(--ink);font-family:var(--sans)}
@keyframes drift{to{background-position:100% 60%,0 40%,0 0}}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stHeader"]{display:none!important}
[data-testid="stMainBlockContainer"],.block-container{max-width:1320px;padding:calc(var(--u)*12) var(--pad) calc(var(--u)*21)!important}
[data-testid="stVerticalBlock"],[data-testid="stHorizontalBlock"]{gap:var(--gap)!important}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:var(--in)!important}
.stMarkdown,.stMarkdown p{margin:0}
.stApp label p,.stApp [data-testid="stWidgetLabel"] p{color:var(--ink);font-family:var(--sans)}
.st-key-fxjs{position:absolute;width:0;height:0;overflow:hidden;opacity:0;pointer-events:none}

/* ── corner logo ── */
.corner{position:fixed;top:calc(var(--u)*2.5);left:calc(var(--u)*3);z-index:1001;display:flex;align-items:center;gap:0;padding:var(--u) calc(var(--u)*2) var(--u) var(--u);border-radius:999px;background:rgba(11,16,38,.72);backdrop-filter:blur(16px);border:1px solid var(--line);box-shadow:0 6px 0 -2px rgba(138,147,255,.2),0 18px 40px -12px rgba(0,0,0,.7);animation:cornerin .9s var(--spring) backwards}
@keyframes cornerin{from{translate:-30px -30px;opacity:0}}
.corner .wm{font-family:var(--disp);font-weight:800;letter-spacing:.22em;font-size:.95rem;margin-left:var(--u)}
.corner .sub{max-width:0;overflow:hidden;white-space:nowrap;opacity:0;font-size:.85rem;color:var(--muted);transition:max-width .6s var(--spring),opacity .3s,margin .4s}
.corner:hover .sub{max-width:220px;opacity:1;margin-left:var(--in)}
.lg-ring{transform-origin:20px 20px;animation:spin 9s linear infinite}
.lg-tri{transform-origin:20px 22px;animation:breathe 3.4s ease-in-out infinite}
.lg-r1,.lg-r2{stroke-dasharray:16;animation:flow 1.8s linear infinite}
.lg-r2{animation-delay:-.9s}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes breathe{50%{transform:scale(1.06)}}
@keyframes flow{to{stroke-dashoffset:-32}}
@keyframes ang{to{--ang:360deg}}

/* ── hero and type ── */
.hero{display:grid;grid-template-columns:1.1fr .9fr;gap:calc(var(--u)*6);align-items:center;padding:var(--pad) 0}
.stApp .hero h1{font-family:var(--disp);font-weight:800;font-size:clamp(2.8rem,5.4vw,4.9rem);line-height:1;letter-spacing:-.04em;margin:0 0 var(--gap);padding:0;color:var(--ink)}
.hero p{color:#B5BCDD;line-height:1.7;font-size:1.12rem;max-width:36rem;margin:0}
.w{display:inline-block;animation:wordrise .9s var(--spring) backwards;animation-delay:calc(var(--i)*.09s)}
@keyframes wordrise{from{opacity:0;translate:0 .55em;rotate:5deg}}
.ol{color:transparent;-webkit-text-stroke:2px var(--ink)}
.shine{background:linear-gradient(100deg,var(--a) 0%,var(--b) 32%,#fff 50%,var(--b) 68%,var(--a) 100%);background-size:260% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;animation:shine 3.4s linear infinite}
@keyframes shine{from{background-position:130% 0}to{background-position:-130% 0}}
.sec{display:flex;align-items:baseline;gap:var(--in)}
.sec-t{font-family:var(--disp);font-size:2rem;font-weight:700;letter-spacing:-.025em}
.sec .rule{flex:1;height:1px;background:linear-gradient(90deg,var(--line),transparent)}
.sec-n{font-size:.9rem;color:var(--muted)}
.lbl{font-size:.82rem;font-weight:600;color:var(--muted);letter-spacing:.01em}
.txt{line-height:1.65;font-size:1rem}
.meta{font-size:.9rem;color:var(--muted)}

/* ── layered cards: plate underneath, text lifted on top ── */
.panel,.kpi,.verdict,.step,.prog,.donecard,[data-testid="stVerticalBlockBorderWrapper"]{position:relative;background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,.025));border:1px solid var(--line);border-radius:var(--r);box-shadow:0 1px 0 rgba(255,255,255,.1) inset,0 10px 0 -4px rgba(138,147,255,.18),0 20px 0 -8px rgba(138,147,255,.08),0 32px 50px -22px rgba(0,0,0,.7)}
.panel,.kpi,.verdict,.step,.prog{padding:var(--pad)}
[data-testid="stVerticalBlockBorderWrapper"]{padding:var(--pad)!important}
.panel>*,.kpi>*,.verdict>*,.step>*,.prog>*{position:relative;z-index:2}
.panel::before,.kpi::before,.verdict::before,.step::before{content:"";position:absolute;inset:0;border-radius:inherit;z-index:0;pointer-events:none;opacity:0;transition:opacity .3s;background:radial-gradient(420px 220px at var(--mx,50%) var(--my,0%),rgba(138,147,255,.22),transparent 65%)}
.tilt:hover::before{opacity:1}
.tilt{transform-style:preserve-3d;transform:perspective(1000px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));transition:transform .4s var(--spring),box-shadow .3s}
.tilt:hover{box-shadow:0 1px 0 rgba(255,255,255,.14) inset,0 12px 0 -4px rgba(138,147,255,.26),0 24px 0 -8px rgba(138,147,255,.1),0 40px 60px -22px rgba(0,0,0,.8)}
.tilt>*{transform:translateZ(22px)}
.panel-t{font-family:var(--disp);font-size:1.25rem;font-weight:700;letter-spacing:-.01em;margin-bottom:var(--in)}

/* ── breathing room between boxes (the card shadows eat into the gap) ── */
.panel,.kpi,.verdict,.step,.prog,.tblwrap,[data-testid="stVerticalBlockBorderWrapper"]{margin-bottom:calc(var(--u)*2)}
.panel+.panel,.panel+.verdict,.verdict+.panel,.kpis+.panel,.panel+.kpis{margin-top:var(--gap)}

/* ── verdict ── */
.verdict{display:grid;grid-template-columns:300px 1fr;gap:calc(var(--u)*5);border-top:4px solid var(--c);padding:calc(var(--u)*5) calc(var(--u)*5)}
.vscore{border-right:1px solid var(--line);padding-right:calc(var(--u)*4);display:flex;flex-direction:column;justify-content:center;gap:var(--in)}
.big{font-family:var(--disp);font-weight:800;font-size:clamp(5.2rem,9vw,7.6rem);line-height:.95;letter-spacing:-.05em;color:var(--c);text-shadow:0 0 36px var(--c)}
.big small{font-family:var(--sans);font-size:1.2rem;font-weight:500;color:var(--muted);margin-left:var(--u);letter-spacing:0;text-shadow:none}
.vh{font-family:var(--disp);font-size:2.3rem;font-weight:700;letter-spacing:-.03em;margin:var(--u) 0 var(--in);display:flex;align-items:center;gap:var(--in)}
.vtext p{margin:0;color:#C3CAE8;line-height:1.7;font-size:1.08rem}
.scale{position:relative;margin-top:calc(var(--u)*4)}
.zones{display:flex;height:12px;border-radius:99px;overflow:hidden;gap:3px}
.zones i{display:block}
.pin{position:absolute;top:-8px;width:3px;height:28px;background:var(--ink);transform:translateX(-1px);border-radius:2px;animation:var(--sa,sA) 1.6s var(--spring) backwards}
.pin::before{content:"";position:absolute;top:-5px;left:-4px;width:11px;height:11px;background:var(--ink);transform:rotate(45deg);border-radius:2px}
.ticks{position:relative;height:20px;margin-top:var(--in)}
.ticks span{position:absolute;transform:translateX(-50%);font-size:.82rem;color:var(--muted);font-variant-numeric:tabular-nums}
.ticks span:first-child{transform:none}
.ticks span:last-child{transform:translateX(-100%)}
.delta{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:999px;font-size:.85rem;font-weight:600;color:var(--c);border:1px solid var(--c);background:rgba(255,255,255,.04);animation:pop .7s var(--spring) .8s backwards;width:fit-content}
@keyframes pop{from{opacity:0;scale:.5}}

/* ── animated numbers: count up and down with registered integer properties ── */
.cnt,.cnt1,.cnti{--n:var(--to);animation-duration:1.7s;animation-timing-function:cubic-bezier(.2,.8,.2,1);animation-name:var(--ca,cA)}
.cnt{--t:calc((var(--n) - 4.9) / 10);--w:calc((var(--n) - 49.9) / 100);counter-reset:w var(--w) a calc(var(--t) - var(--w) * 10) b calc(var(--n) - var(--t) * 10)}
.cnt::after{content:counter(w) "." counter(a) counter(b)}
.cnt1{--w:calc((var(--n) - 4.9) / 10);counter-reset:w var(--w) b calc(var(--n) - var(--w) * 10)}
.cnt1::after{content:counter(w) "." counter(b)}
.cnti{counter-reset:w var(--n)}
.cnti::after{content:counter(w)}

/* ── kpis ── */
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--gap)}
.kpis.k3{grid-template-columns:repeat(3,1fr)}
.kpi .v{font-family:var(--disp);font-weight:800;font-size:3rem;line-height:1.05;letter-spacing:-.04em;margin:var(--u) 0}
.kpi .s{font-size:.92rem;color:var(--muted);margin-bottom:var(--in)}
.kpi .s:last-child{margin-bottom:0}
.sevline{display:flex;flex-wrap:wrap;gap:var(--u)}

/* ── pills, segments ── */
.pill{display:inline-block;padding:4px 12px;border-radius:999px;font-size:.82rem;font-weight:600;border:1px solid;white-space:nowrap}
.segs{display:flex;gap:4px}
.seg{flex:1;height:10px;background:rgba(255,255,255,.1);border-radius:3px;overflow:hidden}
.seg i{display:block;height:100%;transform-origin:left;animation:var(--fa,fA) 1s ease-out backwards}
.seg:nth-child(2) i{animation-delay:.12s}.seg:nth-child(3) i{animation-delay:.24s}.seg:nth-child(4) i{animation-delay:.36s}.seg:nth-child(5) i{animation-delay:.48s}
.ghead{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:var(--in)}
.ghead b{font-family:var(--disp);font-size:1.4rem;font-weight:700}
.ghead span{font-size:.92rem;color:var(--muted);margin-left:var(--in)}
.ghead em{font-family:var(--disp);font-style:normal;font-size:2rem;font-weight:800}
.srow{display:grid;grid-template-columns:170px 1fr 48px;gap:var(--in);align-items:center;padding:var(--in) 0;border-top:1px solid var(--line);font-size:1rem}
.srow .n{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
.keyrow{display:flex;justify-content:space-between;align-items:center;font-size:.95rem;padding:var(--u) 0;border-top:1px solid var(--line)}
.keyrow:first-of-type{border-top:0}
.keyrow .d{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:var(--in)}
.keyrow .r{color:var(--muted);font-size:.85rem}

/* ── lists ── */
.ilist{list-style:none;margin:0;padding:0;counter-reset:n}
.ilist li{counter-increment:n;display:flex;gap:var(--in);padding:var(--in) 0;border-top:1px solid var(--line);line-height:1.6;font-size:1.02rem}
.ilist li:first-child{border-top:0;padding-top:0}
.ilist li:last-child{padding-bottom:0}
.ilist li::before{flex:none;min-width:24px;color:var(--b)}
.ilist.num li::before{content:counter(n);font-family:var(--disp);font-weight:800;font-size:1.5rem;line-height:1.1;color:var(--a);-webkit-text-stroke:0}
.ilist.chk li::before{content:"✓";font-weight:800}
.ilist.dot li::before{content:"";min-width:8px;width:8px;height:8px;margin-top:9px;background:var(--b);border-radius:2px}
.ilist.qm li::before{content:"?";font-family:var(--disp);font-weight:800;color:var(--warn);font-size:1.2rem}
.ilist .empty{color:var(--muted)}

/* ── tables with elastic overflow ── */
.elastic{max-height:560px;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:rgba(138,147,255,.5) transparent;mask-image:linear-gradient(to bottom,transparent 0,#000 14px,#000 calc(100% - 14px),transparent 100%)}
.el-in{will-change:transform}
.tblwrap{border:1px solid var(--line);border-radius:var(--r);background:rgba(255,255,255,.04);box-shadow:0 10px 0 -4px rgba(138,147,255,.16),0 20px 0 -8px rgba(138,147,255,.07)}
.tbl{width:100%;border-collapse:separate;border-spacing:0;font-size:1rem}
.tbl th{position:sticky;top:0;z-index:3;background:#151C3F;text-align:left;padding:var(--in) calc(var(--u)*2.5);border-bottom:1px solid var(--line);font-weight:600;font-size:.88rem;color:var(--muted)}
.tbl td{padding:calc(var(--u)*2) calc(var(--u)*2.5);vertical-align:top;border-top:1px solid var(--line);line-height:1.55}
.tbl tbody tr:first-child td{border-top:0}
.tbl tbody tr{transition:background .2s}
.tbl tbody tr:hover{background:rgba(138,147,255,.08)}
.fl{padding:var(--u) var(--u) calc(var(--u)*3)}
.fl details.find:last-child{margin-bottom:0}

/* ── findings ── */
details.find{background:rgba(255,255,255,.05);border:1px solid var(--line);border-left:5px solid var(--c);border-radius:14px;margin-bottom:var(--in);box-shadow:0 8px 0 -4px rgba(138,147,255,.12)}
details.find summary{list-style:none;cursor:pointer;padding:var(--in) calc(var(--u)*3);display:flex;gap:var(--in);align-items:center;flex-wrap:wrap}
details.find summary::-webkit-details-marker{display:none}
details.find summary::after{content:"+";margin-left:auto;color:var(--muted);font-size:1.6rem;line-height:1;transition:rotate .35s var(--spring)}
details.find[open] summary::after{rotate:45deg}
.fid{font-family:var(--mono);font-size:.85rem;color:var(--muted)}
.fcat{font-weight:600;font-size:1.05rem}
.floc{color:var(--muted);font-size:.92rem}
.fbody{padding:var(--in) calc(var(--u)*3) calc(var(--u)*3);border-top:1px solid var(--line)}
details.find[open] .fbody{animation:expand .55s var(--spring)}
@keyframes expand{from{opacity:0;clip-path:inset(0 0 100% 0);translate:0 -10px}}
.fgrid{display:grid;grid-template-columns:1fr 1fr;gap:calc(var(--u)*4);margin-top:var(--in)}
.quote{font-style:italic;color:#C3CAE8;border-left:2px solid var(--a);padding-left:var(--in)}
.rw{margin-top:var(--gap);background:rgba(53,208,186,.08);border:1px solid rgba(53,208,186,.3);border-left:4px solid var(--b);padding:var(--in) calc(var(--u)*2.5);border-radius:10px}
.chip{display:inline-block;padding:4px 12px;border:1px solid var(--line);border-radius:8px;font-size:.9rem;margin:0 var(--u) var(--u) 0;background:rgba(255,255,255,.05)}

/* ── empty state steps ── */
.step .no{font-family:var(--disp);font-weight:800;font-size:3rem;line-height:1;color:transparent;-webkit-text-stroke:2px var(--a)}
.step b{display:block;margin:var(--in) 0 var(--u);font-family:var(--disp);font-size:1.4rem}
.step span{color:#B5BCDD;font-size:1rem;line-height:1.65}
.foot{text-align:center;color:var(--muted);font-size:.9rem}

/* ── progress indicator ── */
.prog-top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:var(--in)}
.prog-top .lbl{font-family:var(--disp);font-size:1.4rem;font-weight:700;color:var(--ink)}
.pct{font-family:var(--disp);font-weight:800;font-size:2.4rem;font-variant-numeric:tabular-nums}
.pbar{height:14px;border-radius:99px;background:rgba(255,255,255,.1);overflow:hidden}
.pbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--a),var(--b));position:relative;transition:width .35s ease-out}
.pbar i::after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,rgba(255,255,255,.55) 50%,transparent 70%);background-size:220% 100%;animation:sheen 1.3s linear infinite}
@keyframes sheen{from{background-position:140% 0}to{background-position:-140% 0}}
.steps{list-style:none;margin:var(--gap) 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:var(--in)}
.steps li{display:flex;align-items:center;gap:var(--in);color:var(--muted);font-size:1rem;transition:color .3s}
.steps li i{flex:none;width:22px;height:22px;border-radius:50%;border:2px solid var(--line);display:grid;place-items:center;font-style:normal;font-size:.8rem;font-weight:800;transition:all .3s var(--spring)}
.steps li.done{color:var(--ink)}
.steps li.done i{background:var(--b);border-color:var(--b);color:#06201B}
.steps li.done i::after{content:"✓"}
.steps li.now{color:var(--ink);font-weight:600}
.steps li.now i{border-color:var(--a);box-shadow:0 0 0 0 rgba(138,147,255,.7);animation:ping 1.2s ease-out infinite}
@keyframes ping{to{box-shadow:0 0 0 10px rgba(138,147,255,0)}}

/* ── success check ── */
svg.chk{width:64px;height:64px;flex:none}
svg.chk.sm{width:34px;height:34px}
.chk-c,.chk-p{fill:none;stroke:var(--good);stroke-linecap:round;stroke-linejoin:round}
.chk-c{stroke-width:3;stroke-dasharray:146;stroke-dashoffset:146;animation:draw .7s ease-out forwards}
.chk-p{stroke-width:4;stroke-dasharray:40;stroke-dashoffset:40;animation:draw .5s ease-out .55s forwards}
@keyframes draw{to{stroke-dashoffset:0}}
.donepop{position:fixed;inset:0;z-index:2000;display:grid;place-items:center;pointer-events:none;animation:donefade 3s ease-in-out forwards;background:radial-gradient(circle at 50% 50%,rgba(11,16,38,.55),transparent 60%)}
.donecard{display:flex;flex-direction:column;align-items:center;gap:var(--in);padding:calc(var(--u)*5) calc(var(--u)*7);background:rgba(15,22,50,.92)!important;animation:donescale 3s var(--spring) forwards}
.donecard .dt{font-family:var(--disp);font-size:1.6rem;font-weight:700}
.donecard .ds{color:var(--muted)}
@keyframes donefade{0%{opacity:0}10%{opacity:1}78%{opacity:1}100%{opacity:0}}
@keyframes donescale{0%{scale:.6}14%{scale:1}100%{scale:1}}

/* ── bottom navigation dock (reveal style) ── */
.st-key-nav{position:fixed!important;left:0;right:0;bottom:calc(var(--u)*3);margin-inline:auto;width:max-content!important;max-width:calc(100vw - 24px);z-index:1000;animation:dockin .9s var(--spring) .15s backwards}
@keyframes dockin{from{translate:0 140%;opacity:0}}
.st-key-nav [data-testid="stRadio"]{width:auto}
.st-key-nav [role="radiogroup"]{position:relative;display:flex;flex-direction:row;flex-wrap:nowrap;align-items:center;gap:6px;padding:var(--u) var(--u) var(--u) calc(var(--u)*7.5);border-radius:999px;background:rgba(11,16,38,.8);backdrop-filter:blur(18px) saturate(1.4);border:1px solid var(--line);box-shadow:0 1px 0 rgba(255,255,255,.1) inset,0 8px 0 -3px rgba(138,147,255,.2),0 18px 0 -8px rgba(138,147,255,.09),0 30px 60px -14px rgba(0,0,0,.8)}
.st-key-nav [role="radiogroup"]::before{content:"";position:absolute;left:calc(var(--u)*1.75);top:50%;translate:0 -50%;width:34px;height:34px;background:conic-gradient(from var(--ang),var(--a),var(--b),var(--a));-webkit-mask:url("__TRI__") center/contain no-repeat;mask:url("__TRI__") center/contain no-repeat;animation:ang 4s linear infinite;filter:drop-shadow(0 0 8px rgba(138,147,255,.7))}
.st-key-nav label{position:relative;display:flex!important;align-items:center;margin:0!important;padding:11px 15px!important;border-radius:999px;cursor:pointer;color:var(--muted);transition:background .3s,color .3s,transform .25s var(--spring)}
.st-key-nav [data-testid="stWidgetLabel"]{display:none!important}
.st-key-nav [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])):not([data-testid="stMarkdownContainer"] *){display:none!important}
.st-key-nav [role="radiogroup"] label::before{content:"";flex:none;width:22px;height:22px;background:currentColor;-webkit-mask-position:center;mask-position:center;-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat}
.st-key-nav label [data-testid="stMarkdownContainer"]{max-width:0;opacity:0;overflow:hidden;white-space:nowrap;margin-left:0;transition:max-width .55s var(--spring),opacity .3s,margin .4s}
.st-key-nav label p{margin:0;font-family:var(--disp);font-weight:700;font-size:1rem;color:inherit}
.st-key-nav label:hover{color:var(--ink);background:rgba(255,255,255,.08)}
.st-key-nav label:hover [data-testid="stMarkdownContainer"],.st-key-nav label:has(input:checked) [data-testid="stMarkdownContainer"]{max-width:140px;opacity:1;margin-left:10px}
.st-key-nav label:has(input:checked){color:#0A1030;background:linear-gradient(135deg,var(--a),var(--b));box-shadow:0 0 26px -4px rgba(138,147,255,.75)}
.st-key-nav label:active{transform:scale(.9)}

/* ── severity filter pills ── */
.st-key-sev [role="radiogroup"]{display:flex;flex-wrap:wrap;gap:var(--u)}
.st-key-sev label{margin:0!important;padding:8px 18px!important;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.05);cursor:pointer;transition:background .25s,transform .2s var(--spring)}
.st-key-sev [data-testid="stWidgetLabel"]{display:none!important}
.st-key-sev [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])):not([data-testid="stMarkdownContainer"] *){display:none!important}
.st-key-sev label p{font-weight:600;font-size:.95rem;margin:0}
.st-key-sev label:hover{transform:translateY(-2px)}
.st-key-sev label:has(input:checked){background:var(--a);border-color:var(--a)}
.st-key-sev label:has(input:checked) p{color:#0A1030}

/* ── the stage: section content unfolds with an elastic overshoot ── */
.st-key-stage{transform-origin:top center;min-height:420px;animation:var(--ua,uA) 1s var(--spring) backwards}

/* ── action buttons: the only pink on the page ── */
.stButton button,.stDownloadButton button{position:relative;width:100%;min-height:58px;border:0!important;border-radius:16px;background:var(--act);color:var(--act-ink);font-family:var(--disp);font-weight:700;font-size:1.08rem;box-shadow:0 6px 0 var(--act-d),0 18px 30px -10px rgba(255,79,160,.45);transform:translateY(0);transition:transform .2s var(--spring),box-shadow .2s,filter .2s}
.stButton button p,.stDownloadButton button p{position:relative;z-index:2;margin:0;color:inherit;font-family:inherit;font-weight:inherit;font-size:inherit;text-shadow:0 1px 0 rgba(255,255,255,.3);transition:transform .2s var(--spring)}
.stButton button:hover,.stDownloadButton button:hover{transform:translateY(-3px);box-shadow:0 9px 0 var(--act-d),0 24px 36px -10px rgba(255,79,160,.55);filter:brightness(1.06);color:var(--act-ink)}
.stButton button:hover p,.stDownloadButton button:hover p{transform:translateY(-2px)}
.stButton button:active,.stDownloadButton button:active{transform:translateY(5px) scale(.96);box-shadow:0 1px 0 var(--act-d),0 4px 10px -4px rgba(255,79,160,.4);transition-duration:.06s;color:var(--act-ink)}
.stButton button:active p,.stDownloadButton button:active p{transform:translateY(1px) scale(.95)}
.stButton button:focus:not(:active):not(:focus-visible),.stDownloadButton button:focus:not(:active):not(:focus-visible){animation:bump .55s var(--spring);color:var(--act-ink)}
@keyframes bump{0%{scale:.93}45%{scale:1.06}100%{scale:1}}
.stButton button[data-testid="stBaseButton-secondary"],.stDownloadButton button[data-testid="stBaseButton-secondary"],.stButton button[kind="secondary"]{background:rgba(255,79,160,.1);color:var(--act);box-shadow:0 6px 0 rgba(255,79,160,.3),inset 0 0 0 1.5px var(--act)}
.stButton button[data-testid="stBaseButton-secondary"] p,.stDownloadButton button[data-testid="stBaseButton-secondary"] p{text-shadow:none}
.stButton button[data-testid="stBaseButton-secondary"]:hover,.stDownloadButton button[data-testid="stBaseButton-secondary"]:hover,.stButton button[kind="secondary"]:hover{color:var(--act);background:rgba(255,79,160,.16);box-shadow:0 9px 0 rgba(255,79,160,.3),inset 0 0 0 1.5px var(--act)}
.stButton button[data-testid="stBaseButton-secondary"]:active,.stDownloadButton button[data-testid="stBaseButton-secondary"]:active{color:var(--act);box-shadow:0 1px 0 rgba(255,79,160,.3),inset 0 0 0 1.5px var(--act)}

/* ── inputs, tabs, uploader ── */
.stTextArea textarea{background:#080D22!important;color:var(--ink)!important;border:1px solid var(--line);border-radius:14px;font-family:var(--mono);font-size:.92rem;line-height:1.65;padding:var(--in)}
.stTextArea textarea:focus{border-color:var(--b);box-shadow:0 0 0 2px rgba(53,208,186,.35)}
.stTextInput input,div[data-baseweb="select"]>div{background:#080D22!important;color:var(--ink)!important;border-color:var(--line)!important;border-radius:12px}
ul[role="listbox"]{background:#10183A!important}
li[role="option"]{color:var(--ink)!important}
li[role="option"][aria-selected="true"],li[role="option"]:hover{background:rgba(138,147,255,.25)!important}
.stTabs [role="tablist"]{gap:var(--u);border:0}
.stTabs [role="tab"]{background:rgba(255,255,255,.06);border:1px solid var(--line);border-radius:999px;padding:8px 20px;height:auto;color:var(--muted);transition:background .25s,color .25s,transform .2s var(--spring)}
.stTabs [role="tab"] p{color:inherit;font-weight:600;font-size:.98rem}
.stTabs [role="tab"]:hover{transform:translateY(-2px);color:var(--ink)}
.stTabs [role="tab"][aria-selected="true"]{background:var(--a);border-color:var(--a);color:#0A1030}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
[data-testid="stFileUploaderDropzone"]{background:rgba(255,255,255,.04)!important;border:1.5px dashed rgba(138,147,255,.5)!important;border-radius:14px!important;padding:var(--pad)!important}
[data-testid="stFileUploaderDropzoneInstructions"] span{color:var(--ink)!important;font-weight:500}
[data-testid="stFileUploaderDropzoneInstructions"] small{color:var(--muted)!important;opacity:1!important}
[data-testid="stFileUploaderDropzone"] button{background:transparent!important;color:var(--act)!important;border:1.5px solid var(--act)!important;border-radius:10px}
[data-testid="stAlert"]{background:rgba(255,255,255,.06);border:1px solid var(--line);border-radius:14px}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.04)}

/* ── hero drawing (plays once) ── */
.beam{stroke-dasharray:400;stroke-dashoffset:400;animation:draw 1s ease-in forwards}
.ray{stroke-dasharray:400;stroke-dashoffset:400;animation:draw .9s ease-out 1.5s forwards}
.inside{opacity:0;animation:show .5s 1s forwards}
.glow{opacity:0;animation:flash 1.2s ease-out 1s}
.late{opacity:0;animation:show .8s 2.2s forwards}
@keyframes show{to{opacity:1}}
@keyframes flash{35%{opacity:.9}100%{opacity:0}}
.hero svg{filter:drop-shadow(0 0 40px rgba(138,147,255,.28))}
.radar-poly{transform-origin:190px 152px;animation:var(--ra,rA) 1.1s var(--spring) backwards}

/* ── small screens and reduced motion ── */
@media (max-width:900px){
 .hero,.verdict,.fgrid,.steps{grid-template-columns:1fr}
 .vscore{border-right:0;padding-right:0}
 .kpis,.kpis.k3{grid-template-columns:1fr 1fr}
 .st-key-nav label:not(:has(input:checked)) [data-testid="stMarkdownContainer"]{max-width:0!important;opacity:0!important;margin-left:0!important}
 .corner .sub{display:none}
}
@media (prefers-reduced-motion:reduce){
 *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
}
__ICONS__
__FAMS__
"""


def _build_css() -> str:
    css = _CSS.replace("__ICONS__", _nav_icons_css()).replace("__FAMS__", _FAMS).replace("__TRI__", _TRI)
    css = "\n".join(line for line in css.splitlines() if line.strip())  # no blank lines inside the style block
    return f"<style>{css}</style>"


FX_CSS = _build_css()

# ───────────────────────────── logos ─────────────────────────────
LOGO_SVG = (
    '<svg viewBox="0 0 40 40" width="36" height="36" aria-hidden="true">'
    '<defs><linearGradient id="lgg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A93FF"/><stop offset="1" stop-color="#35D0BA"/></linearGradient></defs>'
    '<circle class="lg-ring" cx="20" cy="20" r="18" fill="none" stroke="url(#lgg)" stroke-width="1.6" stroke-dasharray="5 6" stroke-linecap="round"/>'
    '<path class="lg-tri" d="M20 9 L31 29 H9 Z" fill="rgba(255,255,255,.1)" stroke="#E9ECFF" stroke-width="1.7" stroke-linejoin="round"/>'
    '<path d="M2 23 L15 21" stroke="#fff" stroke-width="2" stroke-linecap="round"/>'
    '<path class="lg-r1" d="M25 20 L38 14" stroke="#8A93FF" stroke-width="2" stroke-linecap="round"/>'
    '<path class="lg-r2" d="M25 23 L38 30" stroke="#35D0BA" stroke-width="2" stroke-linecap="round"/>'
    "</svg>"
)

_RAY_COLORS = ["#8A93FF", "#74A0F4", "#5FB0E8", "#4FC0DC", "#40CBCB", "#35D0BA"]
_RAYS = "".join(
    f'<path class="ray" d="M224 104 L378 {y}" stroke="{c}" stroke-width="2.6" stroke-linecap="round" fill="none"/>'
    for y, c in zip([52, 72, 92, 112, 132, 152], _RAY_COLORS)
)

HERO_SVG = (
    '<svg viewBox="0 0 390 200" width="100%" style="display:block;margin:auto;max-width:480px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.14);border-radius:20px" aria-hidden="true">'
    '<polygon points="170,30 250,155 90,155" fill="rgba(255,255,255,.06)" stroke="#E9ECFF" stroke-width="1.8" stroke-linejoin="round"/>'
    '<circle class="glow" cx="129" cy="94" r="16" fill="#E9ECFF"/>'
    '<path class="beam" d="M0 118 L129 94" stroke="#fff" stroke-width="2.6" fill="none"/>'
    '<path class="inside" d="M129 94 L224 104" stroke="#9AA3C7" stroke-width="1.2" stroke-dasharray="3 3"/>'
    + _RAYS
    + '<text class="late" x="170" y="185" text-anchor="middle" fill="#E9ECFF" font-size="20" font-weight="700" letter-spacing="8" font-family="Bricolage Grotesque,sans-serif">PRISM</text>'
    '<text class="late" x="378" y="36" text-anchor="end" fill="#8A93FF" font-size="12" font-weight="600" font-family="DM Sans,sans-serif">Verification</text>'
    '<text class="late" x="378" y="176" text-anchor="end" fill="#35D0BA" font-size="12" font-weight="600" font-family="DM Sans,sans-serif">Validation</text>'
    "</svg>"
)

CHECK_SVG = (
    '<svg class="chk{size}" viewBox="0 0 52 52" aria-hidden="true">'
    '<circle class="chk-c" cx="26" cy="26" r="23"/><path class="chk-p" d="M15 27l8 8 15-17"/></svg>'
)

# ───────────────────────────── behaviour that CSS cannot do ─────────────────────────────
# Runs in a zero-height iframe and attaches listeners to the parent page.
# Without it the app still works; you only lose the mouse-follow tilt and the elastic bounce.
FX_JS = """<script>
(function(){try{
 var P=window.parent,D=P.document;
 if(P.__prism)return; P.__prism=true;
 var MAX=7;
 D.addEventListener('mousemove',function(e){
  var el=e.target.closest&&e.target.closest('.tilt'); if(!el)return;
  var r=el.getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=(e.clientY-r.top)/r.height;
  el.style.setProperty('--ry',((px-.5)*2*MAX).toFixed(2)+'deg');
  el.style.setProperty('--rx',((.5-py)*2*MAX).toFixed(2)+'deg');
  el.style.setProperty('--mx',(px*100).toFixed(1)+'%');
  el.style.setProperty('--my',(py*100).toFixed(1)+'%');
 },{passive:true});
 D.addEventListener('mouseout',function(e){
  var el=e.target.closest&&e.target.closest('.tilt');
  if(el&&!el.contains(e.relatedTarget)){el.style.setProperty('--rx','0deg');el.style.setProperty('--ry','0deg');}
 });
 D.addEventListener('wheel',function(e){
  var sc=e.target.closest&&e.target.closest('.elastic'); if(!sc)return;
  var top=sc.scrollTop<=0,bot=sc.scrollTop+sc.clientHeight>=sc.scrollHeight-1;
  if((top&&e.deltaY<0)||(bot&&e.deltaY>0)){
   var inner=sc.firstElementChild; if(!inner)return;
   var d=Math.max(-30,Math.min(30,-e.deltaY*.3));
   inner.style.transition='transform .08s'; inner.style.transform='translateY('+d+'px)';
   clearTimeout(sc.__t);
   sc.__t=setTimeout(function(){inner.style.transition='transform .8s cubic-bezier(.2,1.7,.4,1)';inner.style.transform='';},90);
  }
 },{passive:true});
}catch(err){}})();
</script>"""
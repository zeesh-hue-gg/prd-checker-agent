"""python neon.py        -> dark neon theme
python neon.py undo   -> back to the light theme"""
import sys
from pathlib import Path

NEON = r'''
# NEON START
FX_CSS += """<style>
.stApp{--ink:#EAF2FF;--paper:#070B16;--line:rgba(255,255,255,.14);--muted:#94A3B8;--teal:#22D3EE;--ochre:#FBBF24;color:#EAF2FF;
background:radial-gradient(circle at 15% 10%,rgba(34,211,238,.18),transparent 40%),radial-gradient(circle at 85% 30%,rgba(168,85,247,.2),transparent 45%),#070B16;
background-size:160% 160%;animation:drift 16s ease-in-out infinite alternate;}
.stApp .panel,.stApp .verdict,.stApp .kpis,.stApp .tblwrap,.stApp details.find,.stApp [data-testid="stVerticalBlockBorderWrapper"]{background:rgba(255,255,255,.05)!important;backdrop-filter:blur(14px);border-color:rgba(255,255,255,.14);}
.stApp .tbl th,.stApp .rw,.stApp .chip{background:rgba(255,255,255,.06);border-color:var(--line);}
.stApp .hero p,.stApp .vtext p,.stApp .step span,.stApp .quote,.stApp svg text{color:#CBD5E1;fill:#CBD5E1;}
.stApp .kpi .v[style*="#1B2430"]{color:#EAF2FF!important;}
.stApp .mast svg path{filter:invert(1);}
.stApp .seg{background:rgba(255,255,255,.1);}
.stApp .hero svg{background:#0B1222!important;border-color:rgba(34,211,238,.4)!important;box-shadow:0 0 50px rgba(34,211,238,.22);}
.stApp .hero svg polygon{fill:rgba(255,255,255,.05);stroke:#EAF2FF;filter:drop-shadow(0 0 8px #22D3EE);}
.stApp .hero svg .beam{stroke:#fff;filter:drop-shadow(0 0 6px #fff);}
.stApp .hero svg .ray{filter:brightness(1.7) drop-shadow(0 0 3px rgba(255,255,255,.5));}
.stApp .hero svg text.late{fill:#EAF2FF;}
.stApp .big,.stApp .hero h1 em{text-shadow:0 0 24px currentColor;}
.stApp textarea,.stApp input,.stApp div[data-baseweb="select"]>div,.stApp [data-testid="stFileUploaderDropzone"]{background:#0F172A!important;color:#EAF2FF!important;}
.stApp button[kind="primary"],.stApp button[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,#0891B2,#7C3AED);border:0;color:#fff;}
.stApp button[kind="secondary"],.stApp button[data-testid="stBaseButton-secondary"],.stApp button[role="tab"]{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.3);color:#EAF2FF;}
.stApp button[role="tab"] p{color:#EAF2FF;}
.stApp button[role="tab"][aria-selected="true"]{background:#22D3EE;}
.stApp button[role="tab"][aria-selected="true"] p{color:#070B16;}
@keyframes drift{to{background-position:100% 100%;}}
</style>"""
# NEON END
'''

fx = Path("app/fx.py")
if not fx.exists():
    raise SystemExit("Run add_fx_v2.py first.")
text = fx.read_text(encoding="utf-8").split("\n# NEON START")[0].rstrip() + "\n"
undo = sys.argv[1:] == ["undo"]
fx.write_text(text if undo else text + NEON, encoding="utf-8")
print("Light theme is back." if undo else "Neon on. Refresh the browser.")

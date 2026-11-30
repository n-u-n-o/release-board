"""
Release Board UI kit (Nuno): theme CSS + the visual components the app is built from.

Every component returns an HTML string that the app renders with st.html().
Nothing here knows about the flow; app.py decides what to show when.

  inject_css()                  page theme: fonts, colours, widget styling
  topbar(step, lang)            brand mark + progress dots
  hero(lang)                    landing illustration (original artwork, no logos)
  round_header(rnd, i, n, lang) kicker + title + intro for a round
  evidence_card(card, lang)     the card: source-type tag, event date, body, source + checked date
  group_reveal(group, why, lang)  "Based on your answers, you see this like ..."
  decision_bars(rows, lang)     stacked bars: approve / with conditions / block (+ % labels)
  record_list(...), happened_list(...), small_note(...)
"""
from __future__ import annotations

import html
from datetime import date

import content as C

# ---------------------------------------------------------------------------------
# tokens
# ---------------------------------------------------------------------------------
INK, INK2, INK3 = "#0E1A2B", "#44546A", "#5E6E84"
FOG0, FOG1, FOG2, LINE = "#FFFFFF", "#F4F6F9", "#E3E9F0", "#D5DDE6"
NIGHT, NIGHT2, MIST = "#0B1626", "#15253C", "#A9B6C6"
GLARE, GLARE_INK, SCAN = "#F5A524", "#8A5300", "#5CC8F0"
# data colours (validated with the dataviz checks: diverging blue / grey / red)
DECISION_COLORS = {"approve": "#257DE0", "conditions": "#A8A8A8", "block": "#EC4647"}
DECISION_TEXT = {"approve": "#FFFFFF", "conditions": INK, "block": "#FFFFFF"}

TYPE_STYLE = {
    "regulator": {"bg": "#E7EEF8", "fg": "#1B4F8F", "edge": "#1B64BE"},
    "approval":  {"bg": "#E3F3EC", "fg": "#0B6B4F", "edge": "#0B8A65"},
    "corporate": {"bg": "#FFF1D6", "fg": "#8A5300", "edge": "#D08A00"},
    "court":     {"bg": "#EEE9FA", "fg": "#5536B0", "edge": "#6A4CE2"},
    "news":      {"bg": "#EDF0F4", "fg": "#3E4C5E", "edge": "#6B7A90"},
}

_I = 'width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICONS = {
    "regulator": f'<svg {_I}><path d="M4 1.5h5.5l3 3v10H4z"/><path d="M9.5 1.5v3h3M6 7.5h4.5M6 10h4.5M6 12.5h2.5"/></svg>',
    "approval":  f'<svg {_I}><circle cx="8" cy="8" r="6.25"/><path d="M5.2 8.2l1.9 1.9 3.8-4"/></svg>',
    "corporate": f'<svg {_I}><path d="M2.5 6.5v3h2l5 3v-9l-5 3z"/><path d="M11.75 6.2a2.4 2.4 0 0 1 0 3.6"/></svg>',
    "court":     f'<svg {_I}><path d="M8 2.5v11M5 13.5h6M3 4.5h10M3 4.5L1.5 8.5h3zM13 4.5l-1.5 4h3z"/></svg>',
    "news":      f'<svg {_I}><rect x="2" y="3" width="12" height="10" rx="1.5"/><path d="M4.5 6h4M4.5 8.5h7M4.5 11h7"/></svg>',
    "link":      '<svg width="11" height="11" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 3h7v7M13 3L4 12"/></svg>',
}

GROUP_ICONS = {  # 28px line icons, original drawings
    "engineer":   '<svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="16" cy="16" r="4.5"/><path d="M16 4v4M16 24v4M4 16h4M24 16h4M7.5 7.5l2.8 2.8M21.7 21.7l2.8 2.8M7.5 24.5l2.8-2.8M21.7 10.3l2.8-2.8"/></svg>',
    "driver":     '<svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="16" cy="16" r="11"/><circle cx="16" cy="16" r="2.5"/><path d="M5.5 13.5c3.5 1 7 1.2 10.5 1.2s7-.2 10.5-1.2M14 18.2l-4 7.5M18 18.2l4 7.5"/></svg>',
    "pedestrian": '<svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="17" cy="5.5" r="2.5"/><path d="M16 10l-3 7 4 3 1 8M13 17l-4 4M16 10l4 5 4 1M17 20l-3 8"/></svg>',
    "regulator":  '<svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4v23M10 27h12M5 8h22M5 8l-3 8h6zM27 8l-3 8h6z"/><path d="M2 16a3 2 0 0 0 6 0M24 16a3 2 0 0 0 6 0"/></svg>',
}

_MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pt": ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."],
}


def t(d, lang):
    """Pick the language from a {"en": ..., "pt": ...} dict (falls back to English)."""
    if isinstance(d, dict):
        return d.get(lang) or d.get("en")
    return d


def fmt_date(value, lang) -> str:
    if isinstance(value, dict):
        return t(value, lang)
    try:
        d = date.fromisoformat(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{d.day} {_MONTHS[lang][d.month - 1]} {d.year}"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------------------------
# page CSS
# ---------------------------------------------------------------------------------
def inject_css() -> str:
    return f"""
<style>
:root {{
  --rb-ink:{INK}; --rb-ink-2:{INK2}; --rb-ink-3:{INK3};
  --rb-fog-0:{FOG0}; --rb-fog-1:{FOG1}; --rb-fog-2:{FOG2}; --rb-line:{LINE};
  --rb-night:{NIGHT}; --rb-night-2:{NIGHT2}; --rb-mist:{MIST};
  --rb-glare:{GLARE}; --rb-glare-ink:{GLARE_INK}; --rb-scan:{SCAN};
  --rb-mono:'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
}}
header[data-testid="stHeader"] {{ display:none; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 1.1rem; padding-bottom: 4rem; max-width: 720px; }}
html, body, [data-testid="stApp"] {{ -webkit-font-smoothing: antialiased; }}
h1, h2, h3 {{ letter-spacing: -0.015em; }}

/* ---------- top bar ---------- */
.rb-top {{ display:flex; align-items:center; justify-content:space-between; gap:12px; margin: 0 0 .4rem 0; }}
.rb-mark {{ position:relative; font-weight:800; font-size:.82rem; letter-spacing:.16em; color:var(--rb-ink);
  padding:.32rem .6rem; text-transform:uppercase; white-space:nowrap; }}
.rb-mark::before, .rb-mark::after {{ content:""; position:absolute; width:9px; height:9px; border:2px solid var(--rb-glare); }}
.rb-mark::before {{ left:0; top:0; border-right:none; border-bottom:none; }}
.rb-mark::after  {{ right:0; bottom:0; border-left:none; border-top:none; }}
.rb-dots {{ display:flex; gap:5px; align-items:center; }}
.rb-dot {{ width:22px; height:4px; border-radius:2px; background:var(--rb-fog-2); }}
.rb-dot.done {{ background:var(--rb-ink); }}
.rb-dot.now {{ background:var(--rb-glare); }}
.rb-steplabel {{ font-family:var(--rb-mono); font-size:.72rem; color:var(--rb-ink-3); margin-left:8px; white-space:nowrap; }}

/* ---------- hero ---------- */
.rb-hero {{ background:var(--rb-night); border-radius:18px; overflow:hidden; color:#fff; margin-bottom: .6rem; }}
.rb-hero svg {{ display:block; width:100%; height:auto; }}
.rb-hero-body {{ padding: 1.1rem 1.4rem 1.4rem 1.4rem; }}
.rb-kicker {{ font-family:var(--rb-mono); font-size:.74rem; letter-spacing:.06em; text-transform:uppercase; color:var(--rb-glare-ink); }}
.rb-hero .rb-kicker {{ color:var(--rb-glare); }}
.rb-h1 {{ color:#fff; font-size:clamp(1.65rem, 5.2vw, 2.25rem); line-height:1.12; font-weight:800; letter-spacing:-0.02em; margin:.35rem 0 .6rem 0; }}
.rb-hero .rb-lede {{ color:#C9D3DF; font-size:1.02rem; line-height:1.55; margin:0; }}
.rb-chips {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:1rem; }}
.rb-chip {{ font-family:var(--rb-mono); font-size:.78rem; color:#fff; border:1px solid rgba(255,255,255,.22);
  border-radius:999px; padding:.22rem .7rem; }}
.rb-lang {{ font-family:var(--rb-mono); font-size:.78rem; margin-top:.9rem; color:var(--rb-mist); }}
.rb-lang a {{ color:#fff; text-decoration:none; border-bottom:1px solid var(--rb-glare); margin-left:.35rem; }}
.rb-lang b {{ color:var(--rb-glare); margin-left:.35rem; }}

/* ---------- consent ---------- */
.rb-consent {{ background:var(--rb-fog-0); border:1px solid var(--rb-line); border-radius:14px; padding:1rem 1.2rem; }}
.rb-h3 {{ font-size:1rem; font-weight:700; color:var(--rb-ink); margin:0 0 .45rem 0; }}
.rb-consent ul {{ margin:0; padding-left:1.1rem; color:var(--rb-ink-2); font-size:.93rem; line-height:1.5; }}
.rb-consent li {{ margin:.18rem 0; }}

/* ---------- section headers ---------- */
.rb-h2 {{ font-size:clamp(1.45rem, 4.6vw, 1.85rem); font-weight:800; line-height:1.15; letter-spacing:-0.02em; color:var(--rb-ink); margin:.25rem 0 .45rem 0; text-wrap:balance; }}
.rb-section .rb-lede {{ color:var(--rb-ink-2); font-size:1rem; line-height:1.55; margin:0 0 .4rem 0; }}

/* ---------- evidence card ---------- */
.rb-card {{ --edge:{TYPE_STYLE['regulator']['edge']}; position:relative; background:var(--rb-fog-0); border:1px solid var(--rb-line);
  border-radius:14px; padding:1rem 1.15rem .85rem 1.15rem; margin:.7rem 0;
  background-image:
    linear-gradient(var(--edge) 0 0), linear-gradient(var(--edge) 0 0),
    linear-gradient(var(--edge) 0 0), linear-gradient(var(--edge) 0 0),
    linear-gradient(var(--edge) 0 0), linear-gradient(var(--edge) 0 0),
    linear-gradient(var(--edge) 0 0), linear-gradient(var(--edge) 0 0);
  background-repeat:no-repeat;
  background-size: 16px 2px, 2px 16px, 16px 2px, 2px 16px, 16px 2px, 2px 16px, 16px 2px, 2px 16px;
  background-position: left 7px top 7px, left 7px top 7px, right 7px top 7px, right 7px top 7px,
                       left 7px bottom 7px, left 7px bottom 7px, right 7px bottom 7px, right 7px bottom 7px; }}
.rb-card-top {{ display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin:.1rem .15rem .55rem .15rem; }}
.rb-tag {{ display:inline-flex; align-items:center; gap:6px; font-size:.74rem; font-weight:650; letter-spacing:.02em;
  border-radius:999px; padding:.2rem .62rem .2rem .5rem; }}
.rb-when {{ font-family:var(--rb-mono); font-size:.74rem; color:var(--rb-ink-3); text-transform:uppercase; letter-spacing:.04em; }}
.rb-h4 {{ font-size:1.08rem; line-height:1.3; font-weight:700; margin:0 .15rem .35rem .15rem; color:var(--rb-ink); }}
.rb-card .rb-body {{ font-size:.97rem; line-height:1.55; color:var(--rb-ink-2); margin:0 .15rem; }}
.rb-card .rb-note {{ font-size:.85rem; font-style:italic; color:var(--rb-ink-3); margin-top:.45rem; }}
.rb-card-foot {{ display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; border-top:1px dashed var(--rb-line);
  margin:.75rem .15rem 0 .15rem; padding-top:.5rem; font-family:var(--rb-mono); font-size:.72rem; color:var(--rb-ink-3); }}
.rb-card-foot a {{ color:var(--rb-ink-2); text-decoration:none; border-bottom:1px solid var(--rb-line); }}
.rb-card-foot a:hover {{ color:var(--rb-ink); border-bottom-color:var(--rb-ink); }}

/* ---------- question blocks ---------- */
.rb-q {{ font-weight:700; font-size:1.06rem; line-height:1.35; margin:1.1rem 0 .1rem 0; color:var(--rb-ink); }}
.rb-q-hint {{ font-size:.86rem; color:var(--rb-ink-3); margin:0 0 .35rem 0; }}
.rb-divider {{ height:1px; background:var(--rb-line); margin:1.2rem 0 .2rem 0; }}

/* Streamlit radio -> option cards (decision) */
div[data-testid="stRadioGroup"] {{ display:flex; flex-direction:column; gap:.45rem; width:100%; }}
div[data-testid="stRadioGroup"] > div {{ width:100%; }}
label[data-testid="stRadioOption"] {{
  background:var(--rb-fog-0); border:1px solid var(--rb-line); border-radius:12px; padding:.72rem .9rem; margin:0;
  width:100%; transition:border-color .12s, box-shadow .12s; }}
label[data-testid="stRadioOption"]:hover {{ border-color:var(--rb-ink-3); }}
label[data-testid="stRadioOption"]:has(input:checked) {{ border-color:var(--rb-ink); box-shadow: inset 0 0 0 1px var(--rb-ink); background:#FBFCFE; }}
label[data-testid="stRadioOption"] p {{ font-size:1rem; font-weight:600; }}

/* pills (evidence picks, Likert): wrap long labels, ink when selected */
button[data-variant="pills"] {{ max-width:100%; height:auto; min-height:2.3rem; padding-top:.35rem; padding-bottom:.35rem; }}
button[data-variant="pills"] p {{ font-size:.92rem; white-space:normal; text-align:left; line-height:1.3; overflow:visible; text-overflow:clip; }}
button[data-variant="pills"][data-selected="true"] {{ background:var(--rb-ink) !important; color:#fff !important; border-color:var(--rb-ink) !important; }}
button[data-variant="pills"][data-selected="true"] p {{ color:#fff !important; }}

/* agreement statements: a 1-5 linear scale, as in the Poll 1 form (keys pf_b1 ... pf_b10) */
[class*="st-key-pf_"], [class*="st-key-pf_"] [data-testid="stButtonGroup"] {{ width:100% !important; max-width:100% !important; }}
[class*="st-key-pf_"] [role="radiogroup"] {{ display:flex !important; flex-wrap:nowrap !important; gap:8px !important;
  width:100% !important; max-width:none !important; }}
[class*="st-key-pf_"] button[data-variant="pills"] {{ flex:1 1 0 !important; min-width:0 !important; max-width:none !important;
  justify-content:center !important; padding-left:0 !important; padding-right:0 !important; min-height:2.6rem; }}
[class*="st-key-pf_"] button[data-variant="pills"] p {{ font-family:var(--rb-mono); font-weight:600; font-size:1rem; text-align:center; }}
.rb-scale-ends {{ display:flex; justify-content:space-between; gap:12px; margin:-.55rem 2px .2rem 2px;
  font-size:.78rem; line-height:1.3; color:var(--rb-ink-3); }}
.rb-scale-ends span:last-child {{ text-align:right; }}
.rb-scale-key {{ display:grid; grid-template-columns:repeat(5, minmax(0, 1fr)); gap:8px; margin:.7rem 0 .2rem 0;
  padding:.65rem .5rem; background:#FFFFFF; border:1px solid var(--rb-line); border-radius:12px; }}
.rb-scale-key div {{ text-align:center; font-size:.74rem; line-height:1.25; color:var(--rb-ink-2); }}
.rb-scale-key b {{ display:block; font-family:var(--rb-mono); font-size:.95rem; color:var(--rb-ink); margin-bottom:.15rem; }}

/* primary button */
button[data-testid="stBaseButton-primary"] {{ font-weight:700; padding:.65rem 1rem; }}

/* ---------- group reveal ---------- */
.rb-reveal {{ background:var(--rb-night); color:#fff; border-radius:18px; padding:1.4rem 1.4rem 1.2rem 1.4rem; position:relative; overflow:hidden; }}
.rb-reveal .rb-kicker {{ color:var(--rb-mist); }}
.rb-reveal-name {{ display:flex; align-items:center; gap:.7rem; margin:.55rem 0 .7rem 0; }}
.rb-reveal-label {{ font-size:clamp(1.6rem, 6vw, 2.2rem); font-weight:800; line-height:1.1;
  background:linear-gradient(transparent 78%, rgba(245,165,36,.55) 78%); }}
.rb-reveal-icon {{ color:var(--rb-glare); display:flex; }}
.rb-reveal .rb-lens, .rb-reveal .rb-why {{ color:#C9D3DF; margin:.2rem 0; line-height:1.5; }}
.rb-reveal .rb-why {{ color:#fff; }}
.rb-reveal .rb-why b {{ color:var(--rb-glare); font-weight:650; }}
.rb-reveal .rb-fine {{ margin-top:.9rem; padding:.7rem .85rem; border-radius:10px; background:var(--rb-night-2); color:var(--rb-mist); font-size:.86rem; }}

/* ---------- results bars ---------- */
.rb-bars {{ background:var(--rb-fog-0); border:1px solid var(--rb-line); border-radius:14px; padding:1rem 1.1rem; margin:.5rem 0 .3rem 0; }}
.rb-bar-row {{ margin:.25rem 0 .8rem 0; }}
.rb-bar-label {{ display:flex; justify-content:space-between; font-size:.88rem; font-weight:650; color:var(--rb-ink); margin-bottom:.3rem; }}
.rb-bar-label small {{ font-family:var(--rb-mono); font-weight:400; color:var(--rb-ink-3); }}
.rb-bar {{ display:flex; gap:2px; height:30px; }}
.rb-seg {{ display:flex; align-items:center; justify-content:center; font-size:.8rem; font-weight:700; min-width:0; overflow:hidden; white-space:nowrap; }}
.rb-seg:first-child {{ border-radius:4px 0 0 4px; }} .rb-seg:last-child {{ border-radius:0 4px 4px 0; }}
.rb-seg:only-child {{ border-radius:4px; }}
.rb-legend {{ display:flex; flex-wrap:wrap; gap:.4rem 1rem; font-size:.82rem; color:var(--rb-ink-2); margin-top:.2rem; }}
.rb-legend i {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:.35rem; vertical-align:-1px; }}

/* ---------- record + what happened ---------- */
.rb-list {{ background:var(--rb-fog-0); border:1px solid var(--rb-line); border-radius:14px; padding:.35rem 1.1rem; }}
.rb-item {{ padding:.7rem 0; border-bottom:1px solid var(--rb-fog-2); }}
.rb-item:last-child {{ border-bottom:none; }}
.rb-item-k {{ font-family:var(--rb-mono); font-size:.72rem; text-transform:uppercase; letter-spacing:.05em; color:var(--rb-ink-3); }}
.rb-item-v {{ font-size:.95rem; color:var(--rb-ink); line-height:1.5; margin-top:.15rem; }}
.rb-item-v .rb-pill {{ display:inline-block; font-size:.78rem; font-weight:650; border-radius:999px; padding:.05rem .55rem; margin-right:.35rem; }}
.rb-small {{ font-size:.84rem; color:var(--rb-ink-3); line-height:1.5; margin:.6rem 0; }}
.rb-sample {{ font-family:var(--rb-mono); font-size:.75rem; font-weight:600; color:#7A1F1F; background:#FDECEC; border:1px dashed #E6A3A3;
  border-radius:8px; padding:.4rem .6rem; margin:.4rem 0; }}

@media (max-width: 480px) {{
  .rb-dot {{ width:14px; }}
  .rb-steplabel {{ display:none; }}
  .rb-hero-body {{ padding: 1rem 1.1rem 1.2rem 1.1rem; }}
}}
</style>
"""


# ---------------------------------------------------------------------------------
# components
# ---------------------------------------------------------------------------------
PROGRESS = ["background", "profile", "reveal", "r1", "r2", "r3", "final"]


def topbar(step: str, lang: str) -> str:
    dots = ""
    label = ""
    if step in PROGRESS or step == "end":
        idx = PROGRESS.index(step) if step in PROGRESS else len(PROGRESS)
        for i, _ in enumerate(PROGRESS):
            cls = "done" if i < idx else ("now" if i == idx else "")
            dots += f'<span class="rb-dot {cls}"></span>'
        if step in PROGRESS:
            label = f'<span class="rb-steplabel">{esc(t(C.UI["step"], lang).format(i=idx + 1, n=len(PROGRESS)))}</span>'
    return f'<div class="rb-top"><div class="rb-mark">{esc(t(C.UI["brand"], lang))}</div><div class="rb-dots">{dots}{label}</div></div>'


HERO_SVG = """
<svg viewBox="0 0 720 300" role="img" aria-label="A road at dusk disappearing into fog and low sun; a dashed detection box around the car ahead reads 'car 0.41?'" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0B1626"/><stop offset=".62" stop-color="#1A2D48"/><stop offset="1" stop-color="#0F1C2F"/>
    </linearGradient>
    <radialGradient id="sun" cx="0.74" cy="0.56" r="0.42">
      <stop offset="0" stop-color="#FFE7B3" stop-opacity="1"/>
      <stop offset=".12" stop-color="#F5A524" stop-opacity=".85"/>
      <stop offset=".45" stop-color="#F5A524" stop-opacity=".18"/>
      <stop offset="1" stop-color="#F5A524" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fog" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#E9EEF4" stop-opacity="0"/>
      <stop offset=".5" stop-color="#E9EEF4" stop-opacity=".38"/>
      <stop offset="1" stop-color="#E9EEF4" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="road" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1B2A40"/><stop offset="1" stop-color="#08111D"/>
    </linearGradient>
  </defs>
  <rect width="720" height="300" fill="url(#sky)"/>
  <rect width="720" height="300" fill="url(#sun)"/>
  <path d="M0 176 L720 176 L720 300 L0 300 Z" fill="#0C1626"/>
  <path d="M340 176 L380 176 L640 300 L80 300 Z" fill="url(#road)"/>
  <g fill="#A9B6C6">
    <path d="M358.6 182 L361.4 182 L362 190 L358 190 Z" opacity=".5"/>
    <path d="M357.4 198 L362.6 198 L363.8 214 L356.2 214 Z" opacity=".65"/>
    <path d="M355.4 226 L364.6 226 L366.8 252 L353.2 252 Z" opacity=".8"/>
    <path d="M352 268 L368 268 L371 300 L349 300 Z" opacity=".9"/>
  </g>
  <path d="M342 176 L84 300" stroke="#A9B6C6" stroke-opacity=".35" stroke-width="2"/>
  <path d="M378 176 L636 300" stroke="#A9B6C6" stroke-opacity=".35" stroke-width="2"/>
  <g opacity=".72">
    <rect x="331" y="188" width="58" height="26" rx="6" fill="#2A3B52"/>
    <rect x="337" y="181" width="46" height="12" rx="4" fill="#33465F"/>
    <rect x="334" y="199" width="10" height="4" rx="2" fill="#EC4647" opacity=".9"/>
    <rect x="376" y="199" width="10" height="4" rx="2" fill="#EC4647" opacity=".9"/>
    <rect x="333" y="213" width="11" height="6" rx="2" fill="#0A1220"/>
    <rect x="376" y="213" width="11" height="6" rx="2" fill="#0A1220"/>
  </g>
  <rect x="0" y="120" width="720" height="120" fill="url(#fog)"/>
  <rect x="322" y="172" width="76" height="54" fill="none" stroke="#5CC8F0" stroke-width="2" stroke-dasharray="6 5"/>
  <rect x="322" y="154" width="74" height="18" fill="#5CC8F0"/>
  <text x="328" y="167" font-family="IBM Plex Mono, ui-monospace, monospace" font-size="11.5" font-weight="600" fill="#0B1626">car 0.41?</text>
  <g stroke="#F5A524" stroke-width="2.5" fill="none" stroke-linecap="square">
    <path d="M18 34 V18 H34"/><path d="M686 18 H702 V34"/><path d="M18 266 V282 H34"/><path d="M686 282 H702 V266"/>
  </g>
  <text x="44" y="38" font-family="IBM Plex Mono, ui-monospace, monospace" font-size="11" fill="#A9B6C6" letter-spacing="1.5">{cam}</text>
  <text x="676" y="276" text-anchor="end" font-family="IBM Plex Mono, ui-monospace, monospace" font-size="11" fill="#A9B6C6" letter-spacing="1">{vis}</text>
</svg>
"""


def hero(lang: str, other_lang_href: str | None) -> str:
    chips = "".join(f'<span class="rb-chip">{esc(x)}</span>' for x in t(C.LANDING["facts"], lang))
    lang_html = ""
    if other_lang_href:
        names = {"en": "English", "pt": "Português"}
        other = "pt" if lang == "en" else "en"
        lang_html = (f'<div class="rb-lang">{esc(t(C.UI["language"], lang))}:<b>{names[lang]}</b>'
                     f'<a href="{esc(other_lang_href)}" target="_self">{names[other]}</a></div>')
    hud = {"en": ("CAM 01 · FRONT", "VISIBILITY ▼"), "pt": ("CÂM 01 · FRENTE", "VISIBILIDADE ▼")}[lang]
    svg = HERO_SVG.replace("{cam}", hud[0]).replace("{vis}", hud[1])
    return f"""
<div class="rb-hero">
  {svg}
  <div class="rb-hero-body">
    <div class="rb-kicker">{esc(t(C.UI["kicker"], lang))}</div>
    <div class="rb-h1" role="heading" aria-level="1">{esc(t(C.LANDING["title"], lang))}</div>
    <div class="rb-lede">{esc(t(C.LANDING["lede"], lang))}</div>
    <div class="rb-chips">{chips}</div>
    {lang_html}
  </div>
</div>"""


def consent_box(lang: str) -> str:
    items = "".join(f"<li>{esc(x)}</li>" for x in t(C.LANDING["consent"], lang))
    return f'<div class="rb-consent"><div class="rb-h3" role="heading" aria-level="2">{esc(t(C.LANDING["consent_title"], lang))}</div><ul>{items}</ul></div>'


def section(kicker: str, title: str, lede: str | None = None) -> str:
    lede_html = f'<div class="rb-lede">{esc(lede)}</div>' if lede else ""
    return f'<div class="rb-section"><div class="rb-kicker">{esc(kicker)}</div><div class="rb-h2" role="heading" aria-level="2">{esc(title)}</div>{lede_html}</div>'


def round_header(rnd: dict, i: int, n: int, lang: str) -> str:
    word = "Round" if lang == "en" else "Ronda"
    of = "of" if lang == "en" else "de"
    return section(f"{word} {i} {of} {n} · {rnd['period']}", t(rnd["title"], lang), t(rnd["intro"], lang))


def evidence_card(card: dict, lang: str) -> str:
    style = TYPE_STYLE[card["type"]]
    tag = (f'<span class="rb-tag" style="background:{style["bg"]};color:{style["fg"]}">'
           f'{ICONS[card["type"]]}{esc(t(C.SOURCE_TYPES[card["type"]], lang))}</span>')
    when = f'<span class="rb-when">{esc(t(C.UI["event"], lang))} · {esc(fmt_date(card["event"], lang))}</span>'
    note = f'<div class="rb-note">{esc(t(card["note"], lang))}</div>' if card.get("note") else ""
    src = f'{esc(t(C.UI["source"], lang))}: {esc(t(card["source"], lang))}'
    if card.get("date"):
        src += f' · {esc(fmt_date(card["date"], lang))}'
    if card.get("url"):
        src = f'<a href="{esc(card["url"])}" target="_blank" rel="noopener">{src} {ICONS["link"]}</a>'
    checked = f'{esc(t(C.UI["checked"], lang))} {esc(fmt_date(C.FACTS_CHECKED, lang))}'
    return f"""
<div class="rb-card" style="--edge:{style['edge']}">
  <div class="rb-card-top">{tag}{when}</div>
  <div class="rb-h4" role="heading" aria-level="3">{esc(t(card['title'], lang))}</div>
  <div class="rb-body">{esc(t(card['body'], lang))}</div>{note}
  <div class="rb-card-foot"><span>{src}</span><span>{checked}</span></div>
</div>"""


def question(text: str, hint: str | None = None) -> str:
    h = f'<div class="rb-q-hint">{esc(hint)}</div>' if hint else ""
    return f'<div class="rb-q">{esc(text)}</div>{h}'


def group_reveal(group: str, why_item: str | None, direction: int, lang: str) -> str:
    g = C.GROUPS[group]
    if why_item is None:
        why = esc(t(C.REVEAL["balanced"], lang))
    else:
        key = {2: "strongly_agreed", 1: "agreed", -1: "disagreed", -2: "strongly_disagreed"}[direction]
        why = f'{esc(t(C.REVEAL[key], lang))} <b>{esc(t(C.PROFILE["items"][why_item]["short"], lang))}</b>.'
    return f"""
<div class="rb-reveal">
  <div class="rb-kicker">{esc(t(C.REVEAL['kicker'], lang))}</div>
  <div class="rb-reveal-name"><span class="rb-reveal-icon">{GROUP_ICONS[group]}</span><span class="rb-reveal-label">{esc(t(g['as'], lang))}</span></div>
  <div class="rb-lens">{esc(t(g['lens'], lang))}</div>
  <div class="rb-why">{esc(t(C.REVEAL['why_lead'], lang))} {why}</div>
  <div class="rb-fine">{esc(t(C.REVEAL['note'], lang))}</div>
</div>"""


def decision_bars(rows: list[dict], lang: str, final: bool = True) -> str:
    """rows: [{"label": str, "n": int, "share": {"approve": .4, "conditions": .5, "block": .1}}]"""
    names = C.FINAL_DECISIONS if final else C.DECISIONS
    out = ""
    for r in rows:
        segs = ""
        for k in ("approve", "conditions", "block"):
            v = r["share"].get(k, 0.0)
            if v <= 0:
                continue
            lab = f"{round(v * 100)}%" if v >= 0.09 else ""
            segs += (f'<div class="rb-seg" style="flex:{v:.4f} 1 0;background:{DECISION_COLORS[k]};color:{DECISION_TEXT[k]}"'
                     f' title="{esc(t(names[k], lang))}: {round(v * 100)}%">{lab}</div>')
        n_txt = esc(t(C.END["players"], lang).format(n=r["n"]))
        out += (f'<div class="rb-bar-row"><div class="rb-bar-label"><span>{esc(r["label"])}</span><small>{n_txt}</small></div>'
                f'<div class="rb-bar">{segs}</div></div>')
    legend = "".join(f'<span><i style="background:{DECISION_COLORS[k]}"></i>{esc(t(names[k], lang))}</span>'
                     for k in ("approve", "conditions", "block"))
    return f'<div class="rb-bars">{out}<div class="rb-legend">{legend}</div></div>'


def _pill(key: str, lang: str, final: bool) -> str:
    names = C.FINAL_DECISIONS if final else C.DECISIONS
    bg = DECISION_COLORS[key]
    fg = DECISION_TEXT[key]
    return f'<span class="rb-pill" style="background:{bg};color:{fg}">{esc(t(names[key], lang))}</span>'


def record_list(answers: dict, lang: str) -> str:
    items = ""
    for i, rnd in enumerate(C.ROUNDS, 1):
        d = answers.get(f"{rnd['id']}_decision")
        ev = answers.get(f"{rnd['id']}_evidence") or []
        ev_txt = " · ".join(t(rnd["evidence"][e], lang) for e in ev)
        word = "Round" if lang == "en" else "Ronda"
        items += (f'<div class="rb-item"><div class="rb-item-k">{word} {i} · {esc(t(rnd["title"], lang))}</div>'
                  f'<div class="rb-item-v">{_pill(d, lang, False) if d else ""}{esc(ev_txt)}</div></div>')
    d = answers.get("final_decision")
    c = answers.get("final_condition")
    items += (f'<div class="rb-item"><div class="rb-item-k">{esc(t(C.FINAL["kicker"], lang))}</div>'
              f'<div class="rb-item-v">{_pill(d, lang, True) if d else ""}{esc(t(C.FINAL["conditions"][c], lang)) if c else ""}</div></div>')
    return f'<div class="rb-list">{items}</div>'


def happened_list(lang: str) -> str:
    items = ""
    for i, rnd in enumerate(C.ROUNDS, 1):
        word = "Round" if lang == "en" else "Ronda"
        items += (f'<div class="rb-item"><div class="rb-item-k">{word} {i} · {esc(t(rnd["title"], lang))}</div>'
                  f'<div class="rb-item-v">{esc(t(rnd["what_happened"], lang))}</div></div>')
    return f'<div class="rb-list">{items}</div>'


def small_note(text: str) -> str:
    return f'<div class="rb-small">{esc(text)}</div>'


def sample_banner(lang: str) -> str:
    return f'<div class="rb-sample">{esc(t(C.UI["sample_banner"], lang))}</div>'


def scale_key(lang: str) -> str:
    """The five points of the agreement scale, once above the statements."""
    cells = "".join(f"<div><b>{v}</b>{esc(t(C.LIKERT[v], lang))}</div>" for v in sorted(C.LIKERT))
    return f'<div class="rb-scale-key" aria-hidden="true">{cells}</div>'


def scale_ends(lang: str) -> str:
    """End labels under each 1-5 row, like the Google Forms linear scale."""
    lo, hi = min(C.LIKERT), max(C.LIKERT)
    return f'<div class="rb-scale-ends"><span>{lo} · {esc(t(C.LIKERT[lo], lang))}</span><span>{esc(t(C.LIKERT[hi], lang))} · {hi}</span></div>'


def divider() -> str:
    return '<div class="rb-divider"></div>'

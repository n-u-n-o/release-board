"""
The Release Board: clickable prototype of the Poll 2 demo (Group CS10).

    streamlit run app.py
    open http://localhost:8501/?src=poster        # src tags the channel a play came from
    open http://localhost:8501/?lang=pt           # Portuguese

Flow (roadmap "Poll 2"): landing + consent -> 5 profiling questions -> inferred group
(no override) -> 3 board rounds -> final decision -> end screen ("how others like you
voted", what actually happened, share link). Nothing is saved until the final submit.

UI kit and visual design: Nuno (6). Storage backend and classifier hook: José (2) and
Gustavo (3). Words: content.py.
"""
from __future__ import annotations

import os
import re
import time
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import streamlit as st

import content as C
import ui
from profiling import RULE_ID, infer_group
from storage import get_storage, is_sample

HERE = Path(__file__).parent
st.set_page_config(page_title="Release Board · CS10", page_icon=str(HERE / "static" / "favicon.png"),
                   layout="centered", initial_sidebar_state="collapsed")

STEPS = ["landing", "background", "profile", "reveal", "r1", "r2", "r3", "final", "end"]
MIN_GROUP_N = 5  # don't show a group's answers until it has this many plays


def public_url() -> str:
    url = os.environ.get("RB_PUBLIC_URL")
    if not url:
        try:
            url = st.secrets.get("public_url")
        except Exception:  # no secrets file in local runs
            url = None
    return url or "https://example.org/release-board"  # placeholder until the demo is deployed


# ----------------------------------------------------------------------------- state
ss = st.session_state
if "step" not in ss:
    qp = st.query_params
    lang = qp.get("lang", "en")
    ss.lang = lang if lang in C.LANGS else C.LANGS[0]
    src = qp.get("src", "direct").lower()
    ss.src = src if re.fullmatch(r"[a-z0-9_-]{1,24}", src) else "other"
    ss.step = "landing"
    ss.answers = {}
    ss.t0 = None
    ss.submitted = False
L = ss.lang
T = lambda d: ui.t(d, L)  # noqa: E731


def go(step: str) -> None:
    ss.step = step
    st.rerun()


def show(html: str) -> None:
    # st.markdown keeps inline SVG (st.html strips it). One line, so Markdown never
    # treats indentation or blank lines inside the HTML as text.
    st.markdown(re.sub(r"\s*\n\s*", " ", html).strip(), unsafe_allow_html=True)


def scroll_to_top(step: str) -> None:
    # Streamlit keeps the scroll position between reruns; jump to the top once per new screen
    if ss.get("_scrolled_for") == step:
        return
    ss._scrolled_for = step
    st.html(f'<script data-step="{step}">const m=document.querySelector(\'[data-testid="stMain"]\');'
            f'if(m){{m.scrollTo({{top:0,behavior:"instant"}});}}</script>', unsafe_allow_javascript=True)


show(ui.inject_css())
show(ui.topbar(ss.step, L))


# ----------------------------------------------------------------------------- screens
def landing() -> None:
    other = None
    if len(C.LANGS) > 1:
        o = "pt" if L == "en" else "en"
        other = f"?lang={o}&src={ss.src}"
    show(ui.hero(L, other))
    show(ui.consent_box(L))
    ok = st.checkbox(T(C.LANDING["consent_box"]), key="consent")
    if st.button(T(C.UI["start"]), type="primary", width="stretch"):
        if not ok:
            st.warning(T(C.UI["need_consent"]))
        else:
            ss.t0 = time.time()
            go("background")


def background() -> None:
    """Section A of Poll 1: background facts. Stored as reference labels; never used for the group."""
    show(ui.section(T(C.BACKGROUND["kicker"]), T(C.BACKGROUND["title"]), T(C.BACKGROUND["lede"])))
    vals = {}
    for i, (item, q) in enumerate(C.BACKGROUND["items"].items(), 1):
        show(ui.question(f"{i}. {T(q['q'])}"))
        opts = q["options"]
        vals[item] = st.pills(T(q["q"]), options=list(opts), format_func=lambda k, o=opts: T(o[k]),
                              key=f"bg_{item}", label_visibility="collapsed")
    show(ui.divider())
    if st.button(T(C.UI["next"]), type="primary", width="stretch", key="next_background"):
        if any(v is None for v in vals.values()):
            st.warning(T(C.UI["need_all"]))
        else:
            ss.answers.update(vals)
            go("profile")


def profile() -> None:
    """Section B of Poll 1: attitude statements on a 1-5 scale. These give the group."""
    show(ui.section(T(C.PROFILE["kicker"]), T(C.PROFILE["title"]), T(C.PROFILE["lede"])))
    show(ui.scale_key(L))
    vals = {}
    for i, (item, q) in enumerate(C.PROFILE["items"].items(), 1):
        show(ui.question(f"{i}. {T(q)}"))
        vals[item] = st.pills(T(q), options=list(C.LIKERT), format_func=str,
                              key=f"pf_{item}", label_visibility="collapsed")
        show(ui.scale_ends(L))
    show(ui.divider())
    if st.button(T(C.UI["next"]), type="primary", width="stretch", key="next_profile"):
        if any(v is None for v in vals.values()):
            st.warning(T(C.UI["need_all"]))
        else:
            ss.answers.update(vals)
            group, why, direction = infer_group(vals)
            ss.answers.update(group=group, why=why, why_dir=direction)
            go("reveal")


def reveal() -> None:
    a = ss.answers
    show(ui.group_reveal(a["group"], a["why"], a["why_dir"], L))
    st.write("")
    if st.button(T(C.UI["join"]), type="primary", width="stretch"):
        go("r1")


def board_round(idx: int) -> None:
    rnd = C.ROUNDS[idx]
    rid, group = rnd["id"], ss.answers["group"]
    show(ui.round_header(rnd, idx + 1, len(C.ROUNDS), L))
    for card in rnd["cards"]:
        show(ui.evidence_card(card, L))
    show(ui.divider())
    show(ui.question(T(rnd["decision_q"])))
    dec = st.radio(T(rnd["decision_q"]), options=list(C.DECISIONS), index=None,
                   format_func=lambda k: T(C.DECISIONS[k]), width="stretch",
                   key=f"{rid}_dec", label_visibility="collapsed")
    show(ui.question(T(rnd["evidence_q"][group]), T(C.UI["pick_up_to_two"])))
    ev = st.pills(T(rnd["evidence_q"][group]), options=list(rnd["evidence"]), selection_mode="multi",
                  format_func=lambda k: T(rnd["evidence"][k]), key=f"{rid}_ev", label_visibility="collapsed",
                  wrap=True)
    if len(ev) > 2:
        st.caption(f":red[{T(C.UI['too_many'])}]")
    show(ui.divider())
    nxt = STEPS[STEPS.index(rid) + 1]
    if st.button(T(C.UI["next"]), type="primary", width="stretch", key=f"{rid}_next"):
        if dec is None or not ev:
            st.warning(T(C.UI["need_answer"]))
        elif len(ev) > 2:
            st.warning(T(C.UI["too_many"]))
        else:
            ss.answers[f"{rid}_decision"] = dec
            ss.answers[f"{rid}_evidence"] = list(ev)
            go(nxt)


def final() -> None:
    show(ui.section(T(C.FINAL["kicker"]), T(C.FINAL["title"])))
    show(ui.question(T(C.FINAL["q"])))
    dec = st.radio(T(C.FINAL["q"]), options=list(C.FINAL_DECISIONS), index=None,
                   format_func=lambda k: T(C.FINAL_DECISIONS[k]), width="stretch",
                   key="final_dec", label_visibility="collapsed")
    show(ui.question(T(C.FINAL["condition_q"]), T(C.UI["pick_one"])))
    cond = st.pills(T(C.FINAL["condition_q"]), options=list(C.FINAL["conditions"]),
                    format_func=lambda k: T(C.FINAL["conditions"][k]), key="final_cond",
                    label_visibility="collapsed", wrap=True)
    show(ui.divider())
    if st.button(T(C.UI["submit"]), type="primary", width="stretch"):
        if dec is None or cond is None:
            st.warning(T(C.UI["need_answer"]))
        elif not ss.submitted:
            ss.answers.update(final_decision=dec, final_condition=cond)
            try:
                save_play()
            except Exception as e:  # network or database trouble: keep the answers, let them press again
                print(f"[release-board] save failed: {e!r}", flush=True)
                st.error(T(C.UI["save_failed"]))
            else:
                ss.submitted = True
                go("end")


def save_play() -> None:
    a = ss.answers
    if "play_id" not in ss:  # one id per play, so pressing again after a failed save never counts twice
        ss.play_id = uuid.uuid4().hex[:12]
    rec = {
        "play_id": ss.play_id,
        "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "app_version": C.APP_VERSION, "lang": L, "src": ss.src,
        "group": a["group"], "group_rule": RULE_ID,
        **{k: a[k] for k in (*C.BACKGROUND["items"], *C.PROFILE["items"])},
        "final_decision": a["final_decision"], "final_condition": a["final_condition"],
        "seconds": int(time.time() - ss.t0) if ss.t0 else "",
    }
    for rnd in C.ROUNDS:
        rec[f"{rnd['id']}_decision"] = a[f"{rnd['id']}_decision"]
        rec[f"{rnd['id']}_evidence"] = "|".join(a[f"{rnd['id']}_evidence"])
    get_storage().save(rec)
    load_plays.clear()


@st.cache_data(ttl=30, show_spinner=False)
def _load_plays() -> list[dict]:
    return get_storage().load_all()


def load_plays() -> list[dict]:
    """Everyone's plays for the end screen; if the database can't be reached, the screen shows no totals."""
    try:
        return _load_plays()
    except Exception as e:
        print(f"[release-board] load failed: {e!r}", flush=True)
        return []


load_plays.clear = _load_plays.clear


def shares(rows: list[dict]) -> dict:
    c = Counter(r["final_decision"] for r in rows)
    n = sum(c.values()) or 1
    return {k: c.get(k, 0) / n for k in ("approve", "conditions", "block")}


def end() -> None:
    a = ss.answers
    group = a["group"]
    show(ui.section(T(C.FINAL["kicker"]), T(C.END["title"])))
    if is_sample():
        show(ui.sample_banner(L))
    plays = load_plays()
    mine = [r for r in plays if r.get("group") == group]
    show(ui.question(T(C.END["others_like_you"])))
    if len(plays) <= 1:
        show(ui.small_note(T(C.END["first"])))
    else:
        rows = []
        if len(mine) >= MIN_GROUP_N:
            rows.append({"label": T(C.GROUPS[group]["label"]), "n": len(mine), "share": shares(mine)})
        rows.append({"label": T(C.END["everyone"]), "n": len(plays), "share": shares(plays)})
        show(ui.decision_bars(rows, L, final=True))
        if len(mine) < MIN_GROUP_N:
            show(ui.small_note(T(C.END["too_few"])))

    show(ui.question(T(C.END["your_record"])))
    show(ui.record_list(a, L))
    show(ui.question(T(C.END["what_happened"])))
    show(ui.happened_list(L))

    show(ui.question(T(C.END["share_title"])))
    url = f"{public_url()}?src=share"
    st.link_button(T(C.END["share_whatsapp"]), f"https://wa.me/?text={quote(T(C.END['share_text']) + ' ' + url)}",
                   type="primary", width="stretch")
    st.caption(T(C.END["copy_link"]))
    st.code(url, language=None)
    show(ui.small_note(T(C.END["method_note"]) + " " +
                       T(C.END["facts_note"]).format(date=ui.fmt_date(C.FACTS_CHECKED, L))))


SCREENS = {"landing": landing, "background": background, "profile": profile, "reveal": reveal,
           "r1": lambda: board_round(0), "r2": lambda: board_round(1), "r3": lambda: board_round(2),
           "final": final, "end": end}
SCREENS[ss.step]()
scroll_to_top(ss.step)

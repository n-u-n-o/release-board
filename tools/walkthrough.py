"""
Click through the whole Release Board and save a screenshot of every screen.
With --video it also records the run (the "recorded walkthrough" in the fallback kit).

    streamlit run app.py &                       # in another terminal
    python tools/walkthrough.py --url http://localhost:8501 --out shots --mobile
    python tools/walkthrough.py --url http://localhost:8501 --out video --video --mobile

Needs: pip install playwright && playwright install chromium
"""
import argparse
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import content as C  # noqa: E402  (labels come from the app's own text, in either language)

# answers used for the run: a regulator-leaning player who studies law and takes the bus
BACKGROUND_PICK = {"a1": "no", "a2": "licence_rarely", "a3": "public_transport", "a4": "yes", "a5": "occasionally"}
VIEW_PICK = (3, 4, 5, 2, 3, 5, 4, 2, 2, 5)  # b1..b10 on the 1-5 scale
ROUND_PICKS = [
    ("Approve with conditions", ["Independent tests in glare, fog, dust and at night", "Measured alert times: how early it warns the driver"]),
    ("Approve with conditions", ["Tests proving warnings leave time to react", "Strict driver monitoring: eyes on the road, hands ready"]),
    ("Block", ["Publication of the RDW test results", "Wait for the EU-wide decision first"]),
]
FINAL_PICK = ("Yes, with conditions", "Independent testing in Portuguese conditions")


REC = []  # [None, (t, jpeg), ...] while recording


def pause(page, ms):
    """Wait; while recording, grab full-resolution frames the whole time."""
    if not REC:
        page.wait_for_timeout(ms)
        return
    end = time.time() + ms / 1000
    while True:
        REC.append((time.time(), page.screenshot(type="jpeg", quality=85)))
        if time.time() >= end:
            break


def settle(page, ms=700):
    """Wait for Streamlit to finish rerunning."""
    pause(page, 250)
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached", timeout=6000)
    except Exception:
        pass
    pause(page, ms)


def slow_scroll(page, video):
    if not video:
        return
    h = page.evaluate("(() => { const m = document.querySelector('[data-testid=\"stMain\"]'); return m ? m.scrollHeight - m.clientHeight : 0; })()")
    page.mouse.move(195, 400)
    y = 0
    while y < h:
        y += 160
        page.mouse.wheel(0, 160)
        pause(page, 220)
    pause(page, 500)
    page.evaluate("document.querySelector('[data-testid=\"stMain\"]')?.scrollTo({top: 0, behavior: 'instant'})")
    pause(page, 300)


def pill(scope, label):
    """Click a Streamlit pill by its exact label."""
    scope.locator('button[data-variant="pills"]').filter(
        has_text=re.compile(rf"^\s*{re.escape(label)}\s*$")).first.click()


def shot(page, out, name, full=True):
    """Streamlit scrolls inside [data-testid=stMain], so grow the viewport to the content height."""
    path = Path(out) / f"{name}.png"
    vp = page.viewport_size
    if full:
        h = page.evaluate("(() => { const m = document.querySelector('[data-testid=\"stMain\"]'); return m ? m.scrollHeight : document.body.scrollHeight; })()")
        page.set_viewport_size({"width": vp["width"], "height": max(vp["height"], int(h))})
        pause(page, 350)
    page.screenshot(path=str(path), full_page=False)
    if full:
        page.set_viewport_size(vp)
        pause(page, 250)
    print("saved", path)


def run(url, out, mobile, video, lang):
    global shot
    Path(out).mkdir(parents=True, exist_ok=True)
    if video:  # screenshots resize the viewport, which would show up in the recording
        shot = lambda *a, **k: None  # noqa: E731
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
        size = {"width": 390, "height": 844} if mobile else {"width": 1280, "height": 900}
        ctx_args = dict(viewport=size, device_scale_factor=2)
        if mobile:
            ctx_args.update(is_mobile=True, has_touch=True)
        ctx = browser.new_context(**ctx_args)
        page = ctx.new_page()
        if video:
            REC.clear()
            REC.append(None)  # recording on
        page.goto(f"{url}/?src=walkthrough&lang={lang}")
        page.wait_for_selector(".rb-hero", timeout=30000)
        settle(page, 1200)
        shot(page, out, "01-landing")
        slow_scroll(page, video)
        consent = "I am 18 or older" if lang == "en" else "Tenho 18 anos"
        page.get_by_text(consent).click()
        settle(page)
        page.get_by_role("button", name=("Start" if lang == "en" else "Começar")).click()
        page.get_by_text(C.BACKGROUND["title"][lang]).first.wait_for(timeout=15000)
        settle(page, 900)
        groups = page.locator('[data-testid="stButtonGroup"]')
        for i, (item, key) in enumerate(BACKGROUND_PICK.items()):
            pill(groups.nth(i), C.BACKGROUND["items"][item]["options"][key][lang])
            settle(page, 450 if not video else 650)
        shot(page, out, "02-about-you")
        page.get_by_role("button", name=("Next" if lang == "en" else "Seguinte")).click()
        page.get_by_text(C.PROFILE["title"][lang]).first.wait_for(timeout=15000)
        settle(page, 900)
        shot(page, out, "03-views-empty")
        groups = page.locator('[data-testid="stButtonGroup"]')
        for i, v in enumerate(VIEW_PICK):
            pill(groups.nth(i), str(v))  # the scale shows 1-5, with the end labels underneath
            settle(page, 450 if not video else 650)
        shot(page, out, "04-views-filled")
        page.get_by_role("button", name=("Next" if lang == "en" else "Seguinte")).click()
        page.wait_for_selector(".rb-reveal", timeout=15000)
        settle(page, 900 if not video else 2500)
        shot(page, out, "05-reveal")
        page.get_by_role("button", name=("Take your seat" if lang == "en" else "Toma o teu lugar")).click()
        for r, (dec, evs) in enumerate(ROUND_PICKS, 1):
            page.wait_for_selector(".rb-card", timeout=15000)
            settle(page, 900)
            shot(page, out, f"{5 + r:02d}-round{r}-cards")
            slow_scroll(page, video)
            if lang == "en":
                page.locator('[data-testid="stRadio"] label[data-testid="stRadioOption"]').filter(has_text=dec).first.click()
                settle(page)
                for ev in evs:
                    pill(page, ev)
                    settle(page, 500)
            else:  # pick by position in Portuguese
                idx = {"Approve": 0, "Approve with conditions": 1, "Block": 2}[dec]
                page.locator('[data-testid="stRadio"] label[data-testid="stRadioOption"]').nth(idx).click()
                settle(page)
                pills = page.locator('[data-testid="stButtonGroup"]').first.locator('button[data-variant="pills"]')
                pills.nth(0).click(); settle(page, 500)
                pills.nth(1).click(); settle(page, 500)
            shot(page, out, f"{5 + r:02d}-round{r}-answered")
            page.get_by_role("button", name=("Next" if lang == "en" else "Seguinte")).click()
            settle(page, 600)
        page.wait_for_selector('[data-testid="stRadio"]', timeout=15000)
        settle(page, 800)
        if lang == "en":
            page.locator('[data-testid="stRadio"] label[data-testid="stRadioOption"]').filter(has_text=FINAL_PICK[0]).first.click()
            settle(page)
            pill(page, FINAL_PICK[1])
        else:
            page.locator('[data-testid="stRadio"] label[data-testid="stRadioOption"]').nth(1).click(); settle(page)
            page.locator('[data-testid="stButtonGroup"]').first.locator('button[data-variant="pills"]').nth(0).click()
        settle(page)
        shot(page, out, "09-final")
        page.get_by_role("button", name=("Submit my decision" if lang == "en" else "Submeter a minha decisão")).click()
        page.wait_for_selector(".rb-bars, .rb-small", timeout=15000)
        settle(page, 1200)
        shot(page, out, "10-end")
        slow_scroll(page, video)
        pause(page, 1500)
        if video:
            frames = [f for f in REC if f]
            REC.clear()
            write_video(frames, Path(out) / "release-board-walkthrough.mp4")
        ctx.close()
        browser.close()


def write_video(frames, path):
    """Frames arrive only when the screen changes: hold each one until the next (variable frame rate -> 30 fps)."""
    import subprocess
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    lines = ["ffconcat version 1.0"]
    for i, (ts, data) in enumerate(frames):
        f = tmp / f"{i:05d}.jpg"
        f.write_bytes(data)
        dur = (frames[i + 1][0] - ts) if i + 1 < len(frames) else 1.0
        lines += [f"file '{f}'", f"duration {max(dur, 0.001):.4f}"]
    lines.append(f"file '{tmp / f'{len(frames) - 1:05d}.jpg'}'")
    (tmp / "list.ffconcat").write_text("\n".join(lines))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.ffconcat"),
                    "-vf", "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], check=True)
    print("video", path, f"({len(frames)} frames)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8501")
    ap.add_argument("--out", default="shots")
    ap.add_argument("--mobile", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--lang", default="en", choices=["en", "pt"])
    a = ap.parse_args()
    t0 = time.time()
    run(a.url, a.out, a.mobile, a.video, a.lang)
    print(f"done in {time.time() - t0:.0f}s")

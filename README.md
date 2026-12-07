# Release Board: demo UI kit and clickable prototype

Group CS10 · Artificial Intelligence and Society · UI and visual design by Nuno (role 6)

A complete, playable version of the Poll 2 demo described in the roadmap. It covers the
landing page and consent, the 15 Poll 1 questions (5 background facts, then 10 statements on a
1–5 agreement scale), the inferred group with no override, three board rounds with evidence
cards, the final decision, and an end screen with "how others like you voted", what actually
happened, and a share link. It runs in English and European Portuguese.

The group is guessed from the 10 statements only. The background facts are Poll 1's reference
labels: they never decide the group, but they let the analysis check the guess against what
players said about themselves (`guess_vs_background` chart).

The look, layout and components are final (Nuno's part). The **words** and two technical
pieces are placeholders that their owners replace without touching the UI:

| Piece | File | Owner | Status |
|---|---|---|---|
| Evidence cards, round texts, per-group framing | `content.py` | André (+ José R1, Diogo R3) | Draft, facts checked 26 Nov 2026 against primary sources |
| Consent / GDPR text | `content.py` → `LANDING["consent"]` | Diogo | Draft |
| Background questions (a1–a5) and statements (b1–b10) | `content.py` → `BACKGROUND`, `PROFILE` | Gustavo | Draft Poll 1 wording of 26 Nov; Q2–5 of the background still to review |
| Group classifier | `profiling.py` + `model.json` | Gustavo | Decision tree trained on Poll 1 (`tree-20261206-n150`, 5 statements, CV accuracy 40%). To retrain, replace `model.json` only |
| Storage backend | `storage.py` | José | CSV backend works; Supabase/Sheet to add |
| Public link for the share button | env `RB_PUBLIC_URL` or `st.secrets["public_url"]` | José | Placeholder `example.org` |

## Run it

You need Python 3.11 or newer. Run everything from inside this folder, so the theme in
`.streamlit/` loads.

```bash
python3 -m venv .venv            # Windows: py -m venv .venv
source .venv/bin/activate        # Windows (Command Prompt): .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py             # opens http://localhost:8501
# http://localhost:8501/?lang=pt         Portuguese
# http://localhost:8501/?src=poster      src = which channel the player came from
```

Next time, activate the environment and run `streamlit run app.py`. Each finished play adds a
row to `data/plays.csv`; delete that file to clear test plays.

To see the end screen with numbers in it, point the app at the invented sample plays. The end
screen then carries a red **SAMPLE DATA** banner, and plays you finish go into the sample file:

```bash
RB_DATA=data/sample_plays.csv streamlit run app.py
# Windows (Command Prompt): set RB_DATA=data/sample_plays.csv  then  streamlit run app.py
# (it stays set until you close that window)
```

`python tools/make_sample_plays.py --n 240` rebuilds the sample file. The other scripts in
`tools/` need a few more packages: `pip install -r requirements-tools.txt`, then
`playwright install chromium` for the screenshots and video (the video also needs ffmpeg).

## How the pieces fit

```
app.py        flow: landing → background → profile → reveal → r1 → r2 → r3 → final → end (session_state.step)
ui.py         theme CSS + components (evidence_card, group_reveal, decision_bars, …) → HTML strings
content.py    every word, EN + PT; option IDs are stored, labels are not
profiling.py  infer_group(answers) -> (group, why_item, direction); RULE_ID is saved with each play
storage.py    SupabaseStorage (online) or CSVStorage (local file): save(record) / load_all();
              FIELDS = the column list (a1–a5 = background option keys, b1–b10 = 1–5 agreement,
              same numbering as Poll 1)
supabase/     schema.sql: the plays table and its access rules
.streamlit/   theme (colours, Inter + IBM Plex Mono served from static/ so it works offline);
              secrets.toml.example shows the settings the live app needs
tools/        make_sample_plays.py · walkthrough.py (screenshots + video) · make_charts.py (results)
              · export_plays.py (database → CSV snapshot) · make_qr.py
```

**Rules that keep the data comparable** (please keep them once the demo is live):

* Never rename an option **key** in `content.py`. Change only its label.
* Every group sees the same option keys. Only the question framing changes per group.
* Fix bugs, but don't change questions after launch (roadmap, Phase 3).
* Keep the statements word for word the same as in the Poll 1 form, on the same 1–5 scale, so the
  classifier trained on Poll 1 reads the same thing here.
* If the columns change, the app keeps an older `data/plays.csv` as `plays-old-<time>.csv`
  and starts a new file, so old and new rows never mix.

## Swapping in the real pieces

* **Classifier.** Replace the body of `infer_group()` and set `RULE_ID = "tree-v1"` (or similar).
  It receives the statement answers `b1`–`b10` (1–5); if it uses only the best ≤5, the others
  are still asked and stored. Keep the return shape. `why_item` is the statement ID shown in the
  "Strongest signal: …" line, and `direction` is the centred answer (−2…+2).
* **Storage.** Already online: see "Going live" below.
* **Link.** `public_url` in the app's secrets is what the share button sends.

## Going live (how the deployed demo is set up)

* **Code:** GitHub `n-u-n-o/release-board` (private), branch `main`. Every push to `main`
  updates the live app within a minute or two.
* **Hosting:** Streamlit Community Cloud, main file `app.py`, Python 3.12. The app is set to
  public in its share settings, so no one needs an account to play.
* **Answers:** Supabase project `release-board` (region eu-west-1, Ireland), table `plays`,
  created with `supabase/schema.sql`. The app may only add plays and read them back. Files on
  Streamlit Community Cloud are wiped whenever the app restarts, so the app never relies on them.
* **Settings:** the app reads `public_url` and `[supabase] url, key` from its Secrets
  (Streamlit app settings → Secrets; format in `.streamlit/secrets.toml.example`). The key is
  never in the repository. Without those settings the app falls back to `data/plays.csv`.
* **Keeping it awake:** free apps sleep after 12 hours without visitors, and the next visitor
  has to click a wake-up button. Open the link once a day while sharing it, and before class.
* **Data snapshot:** put the same `[supabase]` settings in a local `.streamlit/secrets.toml`, then
  `python tools/export_plays.py --out snapshot.csv --until 2026-12-02T23:59Z` and run
  `make_charts.py` on `snapshot.csv`. The Supabase table editor can also export a CSV.
* **Test plays:** use links ending in `?src=test`, then remove them in the Supabase SQL editor:
  `delete from plays where src = 'test';`
* **After the course:** delete the Supabase project, as the consent text promises.

## Channel tags for the spreading campaign

Every link we share carries `?src=`, so we can see which channel brought players in. The
charts script plots plays by channel.

| Channel | Link suffix |
|---|---|
| Campus poster (QR) | `?src=poster` |
| Instagram | `?src=ig` |
| WhatsApp groups | `?src=whatsapp` |
| LinkedIn | `?src=linkedin` |
| End-screen share button | `?src=share` (automatic) |
| Live in class | `?src=class` |

## Privacy choices built into the UI

* Nothing is written until the final submit, so a player can quit at any time.
* Stored: answers, the guessed group, language, channel tag, finish time to the minute, and
  seconds taken (the consent text lists the same). No names, emails, IPs, cookies or user-agent
  strings.
* A group's answers only appear on the end screen once that group has ≥ 5 plays.
* One submission per browser session.

## Results charts (after the data snapshot)

```bash
python tools/make_charts.py --data snapshot.csv --snapshot 2026-11-30T23:59Z \
       --poll1 poll1_groups.csv --confusion cv_predictions.csv --out charts/
```

This writes thirteen PNG charts for the slides and the blog, every number behind them in
`charts/tables/*.csv`, and `summary.md` (headline figures, median play time, and a check for
bursts of repeat plays). `--sample` runs it on the invented data, and every chart then carries
a SAMPLE DATA watermark.

## QR codes for the real link

```bash
python tools/make_qr.py https://<the-app>.streamlit.app --src poster   # also: --src class
```

## Screenshots and the fallback video

```bash
python tools/walkthrough.py --url http://localhost:8501 --out shots --mobile          # PNG per screen
python tools/walkthrough.py --url http://localhost:8501 --out video --mobile --video  # release-board-walkthrough.mp4
```

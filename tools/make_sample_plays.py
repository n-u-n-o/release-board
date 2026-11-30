"""
Make INVENTED plays for testing layouts and charts. Never mix them with real data:
they go to data/sample_plays.csv, and the app / charts stamp everything made from
this file with "SAMPLE DATA".

    python tools/make_sample_plays.py --n 240
"""
import argparse, csv, random, sys, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import content as C                      # noqa: E402
from profiling import ITEMS, WEIGHTS     # noqa: E402
from storage import FIELDS               # noqa: E402

# invented tendencies, only so the sample charts have some shape
LEAN = {  # P(approve, conditions, block) per group, nudged per round
    "engineer":   (0.22, 0.60, 0.18),
    "driver":     (0.38, 0.49, 0.13),
    "pedestrian": (0.08, 0.47, 0.45),
    "regulator":  (0.10, 0.58, 0.32),
}
ROUND_SHIFT = {"r1": 0.00, "r2": 0.05, "r3": -0.03, "final": 0.02}  # + = more blocking
GROUP_MIX = {"engineer": .30, "driver": .26, "pedestrian": .24, "regulator": .20}
SRC_MIX = {"direct": .18, "whatsapp": .26, "ig": .16, "poster": .12, "linkedin": .08, "share": .12, "class": .08}
# invented background per group (Poll 1 section A), so a guess-vs-background chart has some shape
BG_LEAN = {
    "a1": {"engineer": {"yes": .85, "no": .15}, "driver": {"yes": .25, "no": .75},
           "pedestrian": {"yes": .2, "no": .8}, "regulator": {"yes": .15, "no": .85}},
    "a2": {"engineer": {"regularly": .35, "occasionally": .3, "licence_rarely": .2, "no": .15},
           "driver": {"regularly": .8, "occasionally": .15, "licence_rarely": .05, "no": 0},
           "pedestrian": {"regularly": .1, "occasionally": .2, "licence_rarely": .35, "no": .35},
           "regulator": {"regularly": .35, "occasionally": .3, "licence_rarely": .2, "no": .15}},
    "a3": {"engineer": {"walking": .15, "cycling": .1, "car_driver": .3, "car_passenger": .05, "public_transport": .35, "other": .05},
           "driver": {"walking": .05, "cycling": .03, "car_driver": .75, "car_passenger": .05, "public_transport": .1, "other": .02},
           "pedestrian": {"walking": .35, "cycling": .25, "car_driver": .03, "car_passenger": .05, "public_transport": .3, "other": .02},
           "regulator": {"walking": .15, "cycling": .07, "car_driver": .3, "car_passenger": .05, "public_transport": .4, "other": .03}},
    "a4": {"engineer": {"yes": .05, "no": .95}, "driver": {"yes": .1, "no": .9},
           "pedestrian": {"yes": .1, "no": .9}, "regulator": {"yes": .8, "no": .2}},
    "a5": {"engineer": {"daily": .35, "several_weekly": .3, "occasionally": .25, "rarely_never": .1},
           "driver": {"daily": .15, "several_weekly": .2, "occasionally": .35, "rarely_never": .3},
           "pedestrian": {"daily": .7, "several_weekly": .2, "occasionally": .08, "rarely_never": .02},
           "regulator": {"daily": .35, "several_weekly": .3, "occasionally": .25, "rarely_never": .1}},
}


def background(group):
    bg = {a: pick(BG_LEAN[a][group]) for a in C.BACKGROUND["items"]}
    while bg["a2"] == "no" and bg["a3"] == "car_driver":  # keep the invented answers consistent
        bg["a3"] = pick(BG_LEAN["a3"][group])
    return bg


def views(group):
    """Invented 1-5 answers that lean the way the placeholder rule expects for this group."""
    return {i: min(5, max(1, round(random.gauss(3 + 1.4 * w, 1.0)))) for i, w in zip(ITEMS, WEIGHTS[group])}


def pick(weights: dict):
    return random.choices(list(weights), weights=list(weights.values()))[0]


def decision(group, rnd):
    a, c, b = LEAN[group]
    s = ROUND_SHIFT[rnd]
    b2 = max(0.02, b + s); a2 = max(0.02, a - s)
    return random.choices(["approve", "conditions", "block"], weights=[a2, c, b2])[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=240)
    ap.add_argument("--seed", type=int, default=10)
    ap.add_argument("--out", default=str(ROOT / "data" / "sample_plays.csv"))
    args = ap.parse_args()
    random.seed(args.seed)
    start = datetime(2026, 11, 14, 9, 0, tzinfo=timezone.utc)
    rows = []
    for _ in range(args.n):
        g = pick(GROUP_MIX)
        ts = start + timedelta(minutes=random.randint(0, 16 * 24 * 60))
        src = pick(SRC_MIX)
        row = {"play_id": uuid.uuid4().hex[:12], "ts_utc": ts.strftime("%Y-%m-%dT%H:%MZ"),
               "app_version": C.APP_VERSION + "-SAMPLE", "lang": random.choices(["en", "pt"], [.68, .32])[0],
               "src": src, "group": g, "group_rule": "SAMPLE",
               **background(g),
               **views(g),
               "seconds": int(random.lognormvariate(5.4, 0.35))}
        for rnd in C.ROUNDS:
            rid = rnd["id"]
            row[f"{rid}_decision"] = decision(g, rid)
            opts = list(rnd["evidence"])
            w = [random.random() + (0.8 if i == sum(map(ord, g + rid)) % len(opts) else 0) for i in range(len(opts))]
            k = random.choice([1, 2, 2])
            chosen = []
            while len(chosen) < k:
                o = random.choices(opts, weights=w)[0]
                if o not in chosen:
                    chosen.append(o)
            row[f"{rid}_evidence"] = "|".join(chosen)
        row["final_decision"] = decision(g, "final")
        row["final_condition"] = random.choice(list(C.FINAL["conditions"]))
        rows.append(row)
    rows.sort(key=lambda r: r["ts_utc"])
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(f"wrote {len(rows)} SAMPLE plays -> {args.out}")


if __name__ == "__main__":
    main()

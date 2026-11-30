"""
Who-sees-it-how: infer a player's stakeholder group from their views.

PLACEHOLDER RULE (v2, for the Poll 1 statements of 26 Nov). The roadmap has Gustavo
train a small, interpretable classifier on Poll 1 (<=5 questions, cross-validated).
Until then this hand-made linear score keeps the demo playable. To swap it in:

    1. keep the signature  infer_group(answers) -> (group_id, why_item, direction)
    2. set RULE_ID to the new model's name, e.g. "tree-v1"
       (it is stored with every play, so plays scored by different rules can be
       separated in the analysis)

answers: {"b1": 1..5, ..., "b10": 1..5}   (1 = strongly disagree, 5 = strongly agree)

The background answers a1-a5 are deliberately NOT used: as in Poll 1 they are the
reference labels, so the analysis can check the guess against people's background.
"""

RULE_ID = "placeholder-v2"

ITEMS = ("b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10")
# b1 trust in automated driving      b6 data sharing with regulators
# b2 makers must prove safety first  b7 restrict operation in poor visibility
# b3 independent testing required    b8 drivers can tell when it nears its limits
# b4 innovation worth uncertainty    b9 clear warnings are enough
# b5 driver bears the responsibility b10 more evidence when data is missing

# weight of each statement for each group; answers are centred on 3 (neither)
WEIGHTS = {
    #               b1    b2    b3    b4    b5    b6    b7    b8    b9    b10
    "engineer":   (+0.5,  0.0, -0.5, +1.0, +0.5, -0.5,  0.0, +0.5, +0.5, -0.5),
    "driver":     (+1.0, -0.5,  0.0, +0.5, -1.0,  0.0, -0.5, +1.0, +0.5,  0.0),
    "pedestrian": (-1.0, +0.5,  0.0, -0.5, +0.5,  0.0, +1.0, -0.5, -0.5,  0.0),
    "regulator":  ( 0.0, +0.5, +1.0, -0.5,  0.0, +1.0,  0.0,  0.0, -0.5, +1.0),
}
# deterministic tie-break, only used when scores are exactly equal
TIE_ORDER = ("regulator", "pedestrian", "driver", "engineer")


def infer_group(answers: dict) -> tuple[str, str | None, int]:
    """Return (group_id, statement that drove the decision or None, centred answer of that statement)."""
    x = [int(answers[i]) - 3 for i in ITEMS]
    scores = {g: sum(w * xi for w, xi in zip(ws, x)) for g, ws in WEIGHTS.items()}
    best = max(scores.values())
    group = next(g for g in TIE_ORDER if scores[g] == best)
    # the "why": the single answer that pushed this group's score up the most (earliest on ties)
    contrib = [(w * xi, -k, item, xi) for k, (w, xi, item) in enumerate(zip(WEIGHTS[group], x, ITEMS))]
    top = max(contrib)
    if top[0] <= 0:
        return group, None, 0
    return group, top[2], top[3]


if __name__ == "__main__":  # quick self-check: every group is reachable, and none dominates
    import random
    from collections import Counter

    demo = {
        "engineer":   dict(zip(ITEMS, (4, 3, 2, 5, 4, 2, 3, 4, 4, 2))),
        "driver":     dict(zip(ITEMS, (5, 2, 3, 4, 1, 3, 2, 5, 4, 3))),
        "pedestrian": dict(zip(ITEMS, (1, 4, 3, 2, 4, 3, 5, 2, 2, 3))),
        "regulator":  dict(zip(ITEMS, (3, 4, 5, 2, 3, 5, 4, 2, 2, 5))),
    }
    for want, a in demo.items():
        got = infer_group(a)
        print(f"{want:10s} -> {got}")
        assert got[0] == want
    print("neutral    ->", infer_group({i: 3 for i in ITEMS}))
    random.seed(1)
    n = 20000
    mix = Counter(infer_group({i: random.randint(1, 5) for i in ITEMS})[0] for _ in range(n))
    print("random answers ->", {g: f"{100 * c / n:.0f}%" for g, c in mix.most_common()})

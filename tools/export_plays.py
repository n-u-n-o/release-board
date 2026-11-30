"""
Download every play from the online database into a CSV with the same columns as
data/plays.csv. Use it for the data snapshot, then feed the file to make_charts.py.

    python tools/export_plays.py --out snapshot.csv
    python tools/export_plays.py --out snapshot.csv --until 2026-12-02T23:59Z

The database address and key come from .streamlit/secrets.toml ([supabase] url, key)
or from the SUPABASE_URL / SUPABASE_KEY environment variables.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from storage import FIELDS, SupabaseStorage  # noqa: E402


def settings() -> tuple[str, str, str]:
    url, key, table = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY"), os.environ.get("SUPABASE_TABLE")
    secrets = ROOT / ".streamlit" / "secrets.toml"
    if not (url and key) and secrets.exists():
        s = tomllib.loads(secrets.read_text(encoding="utf-8")).get("supabase", {})
        url, key, table = s.get("url"), s.get("key"), s.get("table")
    if not (url and key):
        sys.exit("No database settings: add [supabase] url and key to .streamlit/secrets.toml "
                 "(see secrets.toml.example) or set SUPABASE_URL and SUPABASE_KEY.")
    return url, key, table or "plays"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="snapshot.csv")
    ap.add_argument("--until", help="keep plays finished up to this time (UTC), e.g. 2026-12-02T23:59Z")
    a = ap.parse_args()
    rows = SupabaseStorage(*settings()).load_all()
    if a.until:
        rows = [r for r in rows if r["ts_utc"] <= a.until]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    groups = Counter(r["group"] for r in rows)
    print(f"{len(rows)} plays -> {a.out}   by group: {dict(groups.most_common())}")


if __name__ == "__main__":
    main()

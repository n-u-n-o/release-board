"""
Where plays are saved. One row per finished play; nothing is written before the
last button (see the consent text).

Two backends with the same two methods, save(record) and load_all():
  * SupabaseStorage: the online database, used whenever a [supabase] url + key is
    set in Streamlit secrets (or SUPABASE_URL / SUPABASE_KEY). This is what the
    deployed app uses: files written on Streamlit Community Cloud are wiped when
    the app restarts.
  * CSVStorage: a local file, for local runs, the sample data and the offline
    in-class fallback.
The column list FIELDS is also what tools/make_charts.py and tools/export_plays.py use.
"""
from __future__ import annotations

import csv
import os
import threading
import time
from datetime import datetime
from pathlib import Path

import requests

BACKGROUND_FIELDS = [f"a{i}" for i in range(1, 6)]   # Poll 1 section A: option keys, e.g. "yes", "car_driver"
VIEW_FIELDS = [f"b{i}" for i in range(1, 11)]        # Poll 1 section B: 1-5 agreement
FIELDS = [
    "play_id", "ts_utc", "app_version", "lang", "src",
    "group", "group_rule", *BACKGROUND_FIELDS, *VIEW_FIELDS,
    "r1_decision", "r1_evidence", "r2_decision", "r2_evidence", "r3_decision", "r3_evidence",
    "final_decision", "final_condition", "seconds",
]
# multi-select answers are stored as "id1|id2"

_LOCK = threading.Lock()


class CSVStorage:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _set_aside_old_format(self) -> None:
        """A file written by an older version (other columns) is kept, renamed, never appended to."""
        if not self.path.exists() or self.path.stat().st_size == 0:
            return
        with self.path.open(newline="", encoding="utf-8") as f:
            header = next(csv.reader(f), [])
        if header != FIELDS:
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            self.path.rename(self.path.with_name(f"{self.path.stem}-old-{stamp}{self.path.suffix}"))

    def save(self, record: dict) -> None:
        row = {k: record.get(k, "") for k in FIELDS}
        with _LOCK:
            self._set_aside_old_format()
            new = not self.path.exists() or self.path.stat().st_size == 0
            with self.path.open("a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                if new:
                    w.writeheader()
                w.writerow(row)

    def load_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        with self.path.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))


class SupabaseStorage:
    """Plays in a Supabase (Postgres) table, through its REST API. The key never leaves the server."""

    def __init__(self, url: str, key: str, table: str = "plays", timeout: float = 10.0):
        self.endpoint = f"{url.rstrip('/')}/rest/v1/{table}"
        self.headers = {"apikey": key, "Content-Type": "application/json"}
        if key.startswith("eyJ"):  # legacy anon / service_role keys are JWTs; sb_... keys go in apikey only
            self.headers["Authorization"] = f"Bearer {key}"
        self.timeout = timeout

    def save(self, record: dict) -> None:
        row = {k: (None if record.get(k, "") == "" else record[k]) for k in FIELDS}
        headers = {**self.headers, "Prefer": "return=minimal,resolution=ignore-duplicates"}
        error: Exception | None = None
        for attempt in range(3):  # a retry with the same play_id can never create a second row
            try:
                r = requests.post(self.endpoint, params={"on_conflict": "play_id"}, json=row,
                                  headers=headers, timeout=self.timeout)
                if r.status_code < 300:
                    return
                error = RuntimeError(f"database refused the play: HTTP {r.status_code} {r.text[:300]}")
                if r.status_code < 500 and r.status_code != 429:
                    break  # a bad request or a missing permission will not fix itself
            except requests.RequestException as e:
                error = e
            time.sleep(0.7 * (attempt + 1))
        raise error

    def load_all(self) -> list[dict]:
        rows, page = [], 1000  # Supabase returns at most 1000 rows per request
        while True:
            r = requests.get(self.endpoint, headers=self.headers, timeout=self.timeout,
                             params={"select": ",".join(FIELDS), "order": "ts_utc.asc,play_id.asc",
                                     "limit": page, "offset": len(rows)})
            r.raise_for_status()
            batch = r.json()
            rows.extend(batch)
            if len(batch) < page:
                break
        # same shape as the CSV backend: every value a string, missing values ""
        return [{k: "" if row.get(k) is None else str(row[k]) for k in FIELDS} for row in rows]


def supabase_settings() -> dict | None:
    """{"url", "key", "table"} from SUPABASE_URL / SUPABASE_KEY, or from [supabase] in Streamlit secrets."""
    url, key, table = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY"), os.environ.get("SUPABASE_TABLE")
    if not (url and key):
        try:
            import streamlit as st
            s = st.secrets.get("supabase", {})
            url, key, table = s.get("url"), s.get("key"), s.get("table")
        except Exception:  # no secrets file: a local run
            return None
    return {"url": url, "key": key, "table": table or "plays"} if url and key else None


def data_path() -> Path:
    """RB_DATA lets the layout be tested on the sample file without touching real data."""
    return Path(os.environ.get("RB_DATA", Path(__file__).parent / "data" / "plays.csv"))


def is_sample() -> bool:
    return "RB_DATA" in os.environ and "sample" in data_path().name


def get_storage() -> SupabaseStorage | CSVStorage:
    """The online database when it is configured; a local CSV otherwise. RB_DATA always means a local file."""
    if "RB_DATA" not in os.environ:
        cfg = supabase_settings()
        if cfg:
            return SupabaseStorage(cfg["url"], cfg["key"], cfg["table"])
    return CSVStorage(data_path())

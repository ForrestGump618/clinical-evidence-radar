#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ce.config import SITE_URL, now_utc, read_json
from ce.pipeline import build_snapshot, fetch_all, publish, save_state


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=str(ROOT / "dist"))
    ap.add_argument("--state", default=str(ROOT / "state"))
    ap.add_argument("--archive", default=str(ROOT / "archive"))
    args = ap.parse_args()
    dist_dir, state_dir, archive_dir = Path(args.dist).resolve(), Path(args.state).resolve(), Path(args.archive).resolve()
    now = now_utc()
    t0 = time.monotonic()
    print(f"[ce] refresh started at {now.isoformat()}", flush=True)
    raw, health = fetch_all(now)
    # Carry forward the currently published snapshot so a transient upstream
    # failure never empties the page. Deduplication keeps newest content.
    carry = []
    try:
        r = requests.get(SITE_URL + "data/items.json", params={"t": int(time.time())}, timeout=18, headers={"User-Agent": "ClinicalEvidenceRadar/1.0"})
        if r.ok and isinstance(r.json(), list):
            carry = r.json()
            print(f"[ce] carry-forward: {len(carry)} records", flush=True)
    except Exception as exc:
        print(f"[ce] carry-forward unavailable: {type(exc).__name__}", flush=True)
    if carry:
        raw = raw + carry
    prev_seen = read_json(state_dir / "seen.json", {"items": {}})
    prev_health = read_json(state_dir / "heartbeat.json", {})
    prev_sources = read_json(state_dir / "sources.json", {"sources": []}).get("sources") or []
    data = build_snapshot(now, raw_items=raw, health=health, previous_seen=prev_seen, previous_health=prev_sources, archive_dir=archive_dir)
    data["meta"]["latest_run"]["duration_ms"] = int((time.monotonic() - t0) * 1000)
    publish(data, dist_dir=dist_dir, web_dir=ROOT / "web")
    save_state(data, state_dir=state_dir)
    from ce.config import write_json
    write_json(state_dir / "sources.json", {"updated_at": data["meta"]["site"]["generated_at"], "sources": health})
    stats = data["meta"]["stats"]
    print(f"[ce] done in {time.monotonic() - t0:.1f}s: status={data['meta']['latest_run']['status']} total={stats['total']} trials={stats['trials']} guidelines={stats['guidelines']} ai={stats['ai_assessed']} rule={stats['rule_preassessed']}", flush=True)
    for e in data["meta"]["latest_run"]["errors"]:
        print(f"[ce] source issue {e['source']}: {e['error']}", flush=True)
    return 0 if data["items"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

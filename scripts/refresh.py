#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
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
    prev_sources = read_json(state_dir / "sources.json", {"sources": []}).get("sources") or []
    raw, health = fetch_all(now, previous_health=prev_sources)
    # Carry forward the currently published snapshot so a transient upstream
    # failure never empties the page. Deduplication keeps newest content.
    carry = []
    previous_version = None
    try:
        mr = requests.get(SITE_URL + "data/meta.json", params={"t": int(time.time())}, timeout=15, headers={"User-Agent": "ClinicalEvidenceRadar/1.0"})
        if mr.ok:
            previous_version = ((mr.json().get("site") or {}).get("data_version") or "") or None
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
    data = build_snapshot(now, raw_items=raw, health=health, previous_seen=prev_seen, previous_health=prev_sources, archive_dir=archive_dir)
    data["meta"]["latest_run"]["duration_ms"] = int((time.monotonic() - t0) * 1000)
    publish(data, dist_dir=dist_dir, web_dir=ROOT / "web")
    save_state(data, state_dir=state_dir)
    from ce.config import write_json
    write_json(state_dir / "sources.json", {"updated_at": data["meta"]["site"]["generated_at"], "sources": health})
    stats = data["meta"]["stats"]
    print(f"[ce] done in {time.monotonic() - t0:.1f}s: status={data['meta']['latest_run']['status']} total={stats['total']} trials={stats['trials']} guidelines={stats['guidelines']} ai={stats['ai_assessed']} rule={stats['rule_preassessed']}", flush=True)
    new_version = str(data["meta"]["site"].get("data_version") or "")
    data_changed = bool(new_version and new_version != previous_version)
    def health_signature(sources):
        out = {}
        for s in (sources or []):
            if not isinstance(s, dict):
                continue
            raw = s.get("status")
            state = "degraded" if raw in ("degraded", "error") else "healthy"
            out[str(s.get("id"))] = [state, int(s.get("consecutive_failures") or 0), s.get("quarantine_until") or ""]
        return out
    health_changed = health_signature(health) != health_signature(prev_sources)
    print(f"[ce] data_changed={'true' if data_changed else 'false'} health_changed={'true' if health_changed else 'false'} previous_version={previous_version or ''} version={new_version}", flush=True)
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        try:
            with open(github_output, "a", encoding="utf-8") as fh:
                fh.write(f"data_changed={'true' if data_changed else 'false'}\n")
                fh.write(f"health_changed={'true' if health_changed else 'false'}\n")
                fh.write(f"version={new_version}\n")
                fh.write(f"previous_version={previous_version or ''}\n")
        except OSError:
            pass
    for e in data["meta"]["latest_run"]["errors"]:
        print(f"[ce] source issue {e['source']}: {e['error']}", flush=True)
    return 0 if data["items"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

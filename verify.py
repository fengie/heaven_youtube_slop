"""Check a public edit sheet without network or account access."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise ValueError(f"duplicate field {name}")
        fields[name] = value
    return fields


def read_json(path):
    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique_fields)


def check(shots):
    if not isinstance(shots, list) or not shots:
        raise ValueError("expected a nonempty list of shots")
    cursor = 0
    seen = set()
    for i, shot in enumerate(shots, 1):
        if not isinstance(shot, dict):
            raise ValueError(f"shot {i} must be an object")
        key = shot.get("id")
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError(f"shot {i} needs a unique ID")
        seen.add(key)
        start, end = shot.get("start_ms"), shot.get("end_ms")
        if type(start) is not int or start != cursor:
            raise ValueError(f"shot {i} must start at {cursor} ms")
        if type(end) is not int or end <= start:
            raise ValueError(f"shot {i} needs an integer end after {cursor} ms")
        cursor = end
    return cursor


def main(path):
    config = read_json(ROOT / ".heaven/toolbox-subscriptions.json")
    if (not isinstance(config, dict)
            or config.get("schema") != "heaven-toolbox/child-subscription/v1"
            or config.get("repository") != "fengie/heaven_youtube_slop"
            or not isinstance(config.get("toolboxRevision"), str)
            or not re.fullmatch("[a-f0-9]{40}", config["toolboxRevision"])
            or config.get("capabilities") != []):
        raise ValueError("check the source-only subscription and reviewed revision")
    shots = read_json(path)
    duration = check(shots)
    print(f"Timing OK for {len(shots)} shots, {duration} ms. Rights and release unverified.")


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "example.json")
    except (ValueError, OSError) as exc:
        sys.exit(f"ERROR checking edit sheet or subscription: {exc}")

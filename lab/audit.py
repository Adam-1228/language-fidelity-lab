"""Read a single, explicitly supplied Korean-session window. Emit counts only."""

import argparse
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
HANGUL = re.compile(r"[가-힣]")


@dataclass(frozen=True)
class Update:
    timestamp: datetime
    boundary: int
    compactions: int
    size: str
    han: bool
    hangul: bool


def input_band(value):
    if not isinstance(value, int) or value <= 0:
        return "unknown"
    return "ge_200k" if value >= 200_000 else "lt_200k"


def window(lines: Iterable[str | bytes], limit: int) -> list[Update]:
    """Use only recorded assistant messages, ignoring duplicate event notifications."""
    updates = []
    boundary = compactions = 0
    size = "unknown"
    for line in lines:
        event = json.loads(line)
        kind, p = event["type"], event["payload"]
        if kind == "compacted":
            compactions += 1
        elif kind == "event_msg":
            if p.get("type") in {"task_started", "user_message"}:
                boundary += 1
            if p.get("type") == "token_count" and p.get("info"):
                size = input_band(p["info"]["last_token_usage"].get("input_tokens"))
        elif kind == "response_item" and p.get("type") == "message":
            if p.get("role") == "user":
                boundary += 1
            if p.get("role") != "assistant" or p.get("phase") != "commentary":
                continue
            text = "".join(c["text"] for c in p["content"] if c.get("type") == "output_text")
            if not text.strip():
                raise ValueError("Empty commentary")
            updates.append(Update(datetime.fromisoformat(event["timestamp"]), boundary,
                                  compactions, size, bool(HAN.search(text)),
                                  bool(HANGUL.search(text))))
            if len(updates) == limit:
                return updates
    raise ValueError("Incomplete window")


def check_review(updates, review):
    """Confirm reviewed positions against scripts. Script alone cannot label language."""
    def indices(name):
        values = review[name]
        if len(set(values)) != len(values) or any(
            type(v) is not int or not 1 <= v <= len(updates) for v in values
        ):
            raise ValueError("Invalid review indices")
        return set(values)

    full, ambiguous = indices("full_switches"), indices("ambiguous_fragments")
    observed = {i for i, u in enumerate(updates, 1) if u.han}
    if full & ambiguous or full | ambiguous != observed:
        raise ValueError("Check all Han candidates")
    without_hangul = {i for i, u in enumerate(updates, 1) if not u.hangul}
    if without_hangul != full:
        raise ValueError("Script and review disagree")
    gaps = []
    for i in sorted(indices("immediate_restatements")):
        if i - 1 not in full or i in observed:
            raise ValueError("Expected the next update to be a reviewed restatement")
        a, b = updates[i - 2:i]
        seconds = (b.timestamp - a.timestamp).total_seconds()
        if a.boundary != b.boundary or seconds < 0:
            raise ValueError("Unverified sequence")
        gaps.append(round(seconds * 100))
    return full, ambiguous, gaps


def audit(lines, review):
    n = review["through"]
    if type(n) is not int or n <= 0 or n % 2:
        raise ValueError("This comparison requires two equal halves")
    updates = window(lines, n)
    full, ambiguous, gaps = check_review(updates, review)
    last = updates[-1].compactions

    def tally(predicate):
        selected = {i for i, u in enumerate(updates, 1) if predicate(i, u)}
        return {"messages": len(selected), "switches": len(selected & full),
                "ambiguous": len(selected & ambiguous)}

    return {
        "compactions": last,
        "restatement_gaps_cs": gaps,
        "halves": {
            "first": tally(lambda i, u: i <= n // 2),
            "second": tally(lambda i, u: i > n // 2),
        },
        "preceding_input": {
            band: tally(lambda i, u: u.size == band)
            for band in ("lt_200k", "ge_200k", "unknown")
        },
        "compaction_groups": {
            "before_last": tally(lambda i, u: u.compactions < last),
            "after_last": tally(lambda i, u: u.compactions == last),
        },
        "high_before_last": tally(lambda i, u: u.compactions < last and u.size == "ge_200k"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    try:
        review = json.loads(args.review.read_text(encoding="utf-8"))
        with args.source.open("rb") as stream:
            result = audit(stream, review)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        parser.exit(1, "Cannot validate this log and review. Inspect them privately.\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

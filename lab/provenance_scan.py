"""Read structural fields from compact Codex JSONL, including compressed files.

Results contain pseudonymous linkage for local processing. Only publish aggregate
outputs. No text, file paths, source IDs or event timestamps are returned.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json


def fingerprint(value):
    return sha256(value.encode("utf-8", "surrogatepass")).hexdigest()[:32] if value else None


def file_lines(path, size):
    if path.suffix == ".zst":
        from compression import zstd
        if path.stat().st_size != size:
            raise ValueError("Compressed source changed")
        with zstd.open(path, "rb") as f:
            yield from f
        if path.stat().st_size != size:
            raise ValueError("Compressed source changed")
    else:
        with path.open("rb") as f:
            while size:
                line = f.readline(size)
                if not line:
                    raise ValueError("Short read")
                size -= len(line)
                yield line


def _match_case(payload, expected):
    if (payload.get("role"), payload.get("type"), payload.get("phase")) != (
            "assistant", "message", "commentary"):
        raise ValueError("Expected a progress record")
    text = "".join(x["text"] for x in payload["content"] if x["type"] == "output_text")
    if expected and fingerprint(text.split("<oai-mem-citation>")[0].strip()) != expected:
        raise ValueError("Unmatched evidence")


def summarize(lines, owner, selected=None):
    """Read a single local rollout. selected maps 0-based ordinals to (case, digest)."""
    selected = selected or {}
    stats = Counter()
    receipts, cases, durations = [], {}, {}
    key = lru_cache(maxsize=512)(fingerprint)
    kind = "empty"
    previous_input = previous_turn = current_turn = None
    for ordinal, line in enumerate(lines):
        stats["lines"] += 1
        head = line[:240]
        if ordinal not in selected:
            if b'"type":"event_msg"' in head:
                if not any(t in head for t in (b'"token_count"', b'"task_started"',
                                               b'"task_complete"', b'"turn_aborted"')):
                    continue
            elif not any(t in head for t in (b'"type":"session_meta"', b'"type":"compacted"',
                                              b'"type":"token_usage_record"')):
                if b'"type": "' not in head:
                    continue
        event = json.loads(line)
        tag, body = event["type"], event["payload"]
        if ordinal in selected:
            name, digest = selected[ordinal]
            if tag != "response_item":
                raise ValueError("Evidence is not a response record")
            _match_case(body, digest)
            cases[name] = dict(compactions=stats["compactions"], prior_input=previous_input,
                               same_turn=bool(current_turn and current_turn == previous_turn),
                               turn_position=stats["starts"])
        if tag == "session_meta":
            source = body.get("source")
            kind = "main"
            if isinstance(source, dict) and "subagent" in source:
                kind = "auxiliary"
            if body.get("forked_from_id"):
                stats["fork"] += 1
            if body.get("id") != owner:
                stats["header_mismatch"] += 1
            continue
        if tag == "compacted":
            stats["compactions"] += 1
            continue
        if tag == "event_msg":
            subtype = body.get("type")
            if subtype == "task_started":
                current_turn = body.get("turn_id")
                stats["starts"] += 1
            elif subtype == "token_count":
                last = (body.get("info") or {}).get("last_token_usage") or {}
                if last.get("input_tokens") is not None:
                    previous_input = last["input_tokens"]
                    previous_turn = current_turn
                    stats["snapshots"] += 1
            elif subtype in ("task_complete", "turn_aborted"):
                turn, ms = body.get("turn_id"), body.get("duration_ms")
                if turn and isinstance(ms, int) and ms >= 0:
                    durations[key(turn)] = max(durations.get(key(turn), 0), ms)
                stats[subtype] += 1
            continue
        if tag != "token_usage_record":
            continue
        stats["records"] += 1
        if body.get("thread_id") != owner:
            stats["foreign"] += 1
            continue
        usage = body.get("usage") or {}
        rid = body.get("response_id")
        fields = [usage.get(k) for k in ("total_tokens", "input_tokens", "output_tokens",
                                         "cached_input_tokens")]
        if not rid or any(type(v) is not int or v < 0 for v in fields):
            stats["incomplete"] += 1
            continue
        total, prompt, output, cached = fields
        if prompt + output != total or cached > prompt:
            stats["inconsistent"] += 1
            continue
        receipts.append([fingerprint(rid), key(body.get("turn_id")), key(body.get("root_turn_id")),
                         total, prompt, output, cached])
    if kind == "empty" and stats["lines"]:
        raise ValueError("Missing session header")
    if len(cases) != len(selected):
        raise ValueError("Incomplete case linkage")
    return dict(kind=kind, stats=dict(stats), receipts=receipts, durations=durations, cases=cases)

"""Replay synthetic, single-item schedules. Only the scorer reads gold drift labels."""

import codecs
import re
from dataclasses import dataclass
from itertools import cycle

from lab.corpus import LANGS

MODES = ("single", "points", "utf8", "irregular", "completion",
         "resume", "reconnect", "duplicate", "locale", "cancel")
POLICIES = ("eager", "flat_hold", "scoped_prefix", "scoped_hold")
TRUSTED = {"filename", "quotation", "code", "tool_literal", "deliverable"}
LATIN = "A-Za-zÀ-ÖØ-öø-ÿ"
KANA = "ぁ-ゟァ-ヿ"
HAN = "㐀-䶿一-鿿"
HANGUL = "가-힣"
BANNED = {
    "ko": re.compile(f"[{LATIN}{KANA}{HAN}]"),
    "en": re.compile(f"[{HANGUL}{KANA}{HAN}]"),
    "ja": re.compile(f"[{HANGUL}{LATIN}]"),
    "zh": re.compile(f"[{HANGUL}{LATIN}{KANA}]"),
}


def permits(target, text, ranges=()):
    """A deliberately limited script baseline. Punctuation carries no vote."""
    start = 0
    for left, right, role in ranges:
        if role not in TRUSTED:
            continue
        if BANNED[target].search(text, start, left):
            return False
        start = right
    return not BANNED[target].search(text, start)


@dataclass(frozen=True)
class Event:
    tick: int
    kind: str
    text: str = ""


def byte_chunks(text):
    decoder = codecs.getincrementaldecoder("utf-8")()
    for value in text.encode("utf-8"):
        unit = decoder.decode(bytes([value]))
        if unit:
            yield unit
    decoder.decode(b"", final=True)


def pieces(text, mode):
    if mode == "single":
        yield text
    elif mode == "utf8":
        yield from byte_chunks(text)
    elif mode in {"points", "cancel"}:
        yield from text
    elif mode == "irregular":
        start = 0
        for width in cycle((1, 4, 2, 7, 3)):
            yield text[start:start + width]
            start += width
            if start >= len(text):
                break
    else:
        yield text[:len(text) // 2]
        yield text[len(text) // 2:]


def schedule(text, target, mode):
    """One tick per decoded code point. Completion comes one tick later."""
    if mode not in MODES:
        raise ValueError(mode)
    end = len(text) + 1
    if mode == "resume":
        yield Event(0, "snapshot", text)
        return
    if mode == "locale":
        yield Event(0, "locale", target)
    if mode != "completion":
        elapsed = 0
        for part in pieces(text, mode):
            elapsed += len(part)
            yield Event(elapsed, "delta", part)
            if mode == "cancel" and elapsed >= len(text) // 2:
                yield Event(elapsed + 1, "cancel")
                break
            if mode == "reconnect":
                yield Event(elapsed + 1, "disconnect")
                yield Event(end, "snapshot", text)
                return
    # In cancel mode this is a stale event, which the client must ignore.
    yield Event(end, "complete", text)
    if mode == "duplicate":
        yield Event(end + 1, "complete", text)


class Client:
    """One isolated item. Protected offsets are provided by a trusted task contract."""

    def __init__(self, target, policy, ranges):
        if target not in LANGS or policy not in POLICIES:
            raise ValueError("Unknown target or policy")
        self.target = target
        self.policy = policy
        self.ranges = tuple(tuple(r) for r in ranges) if policy.startswith("scoped") else ()
        self.buffer = ""
        self.closed = False
        self.visible = ""

    def accept(self, event):
        if self.closed:
            return self.visible
        if event.kind == "locale":
            self.target = event.text
        elif event.kind in {"disconnect", "cancel"}:
            self.buffer = self.visible = ""
            self.closed = event.kind == "cancel"
        elif event.kind in {"delta", "complete", "snapshot"}:
            terminal = event.kind != "delta"
            self.buffer = event.text if terminal else self.buffer + event.text
            if self.policy == "eager":
                self.visible = self.buffer
            elif terminal or self.policy == "scoped_prefix":
                allowed = permits(self.target, self.buffer, self.ranges)
                self.visible = self.buffer if allowed else ""
            self.closed = terminal
        else:
            raise ValueError("Unknown event")
        return self.visible


@dataclass(frozen=True)
class Observation:
    offered: bool
    exposed: bool
    final_bad: bool
    lost: bool
    protected_lost: bool
    first_tick: int | None
    first_exposure_tick: int | None


def observe(row, mode, policy):
    """Score every state, including the first character of an unintended span."""
    target = row["target"]
    initial = LANGS[(LANGS.index(target) + 1) % len(LANGS)] if mode == "locale" else target
    client = Client(initial, policy, row["protected"])
    text = row["text"]
    start = row["drift"][0] if row["drift"] else len(text)
    first = exposure = None
    offered = False
    for event in schedule(text, target, mode):
        frame = client.accept(event)
        if not text.startswith(frame):
            raise ValueError("Scoring requires prefix-preserving renderers")
        if len(client.buffer) > start:
            offered = True
        if first is None and any(c.isalpha() for c in frame):
            first = event.tick
        if exposure is None and len(frame) > start:
            exposure = event.tick
    valid = mode != "cancel" and not row["drift"]
    return Observation(
        offered=offered, exposed=exposure is not None, final_bad=len(frame) > start,
        lost=valid and frame != text,
        protected_lost=valid and any(frame[a:b] != text[a:b] for a, b, _ in row["protected"]),
        first_tick=first, first_exposure_tick=exposure,
    )

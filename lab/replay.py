"""A timing control using four fixed labels. No network, model or language classifier."""

import json

CASES = (
    ("正在检查。", False),
    ("확인 중입니다. 正在检查。", False),
    ("`检查.ts` 파일을 확인하고 있어요.", True),
    ("확인 중입니다.", True),
)
ALLOWED = frozenset(text for text, valid in CASES if valid)
PENDING = "진행 중"
CORRECTION = "확인 중입니다."


def schedules(text):
    """Count delivery modes separately, including equivalent short streams."""
    yield "single", [text]
    for split in range(1, len(text)):
        yield "split", [text[:split], text[split:]]
    yield "point", list(text)
    yield "complete", []
    yield "resume", None


def render(text, pieces, *, held):
    """Each element is one observable state. Both policies check complete items."""
    frames = []
    pending = ""
    if pieces is not None:
        for piece in pieces:
            pending += piece
            frames.append(PENDING if held else pending)
    frames.append(text if text in ALLOWED else PENDING)
    if text not in ALLOWED:
        frames.append(CORRECTION)
    return frames


def replay():
    total = invalid = exposures = held_exposures = misses = lost = 0
    for text, valid in CASES:
        for _, pieces in schedules(text):
            total += 1
            direct = render(text, pieces, held=False)
            held = render(text, pieces, held=True)
            if valid:
                lost += int(held[-1] != text or direct[-1] != text)
                continue
            invalid += 1
            # Both invalid fixtures begin their unwanted span with this character.
            visible = any("正" in frame for frame in direct)
            exposures += int(visible)
            held_exposures += int(any("正" in frame for frame in held))
            misses += int(visible and direct[-1] == CORRECTION)
    return dict(schedules=total, invalid=invalid, valid=total - invalid,
                immediate_exposures=exposures, held_exposures=held_exposures,
                final_screen_misses=misses, valid_lost=lost)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))

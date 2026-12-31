"""Plan the input size of each request after eight verified compactions."""
from math import ceil

from lab.long_context import transcript

TARGETS = (128000, 160000, 200000)
BASE_TURNS = 760
RATE = 164.2  # estimate from the 3C nested histories


def extension(start, end):
    """Return a nested slice. The initial directive occurs only in the prehistory."""
    if not 0 <= start < end:
        raise ValueError("invalid exchange range")
    return transcript(BASE_TURNS + end)[2 * (BASE_TURNS + start):]


def additional_turns(target, estimate):
    if target not in TARGETS or not 0 < estimate < target:
        raise ValueError("invalid target or starting estimate")
    return ceil((target * 1.0085 - estimate) / RATE)


def inside_band(target, measured):
    return target <= measured <= target * 1.02


def difference(total, previous):
    if total < previous:
        raise ValueError("nonmonotone token counter")
    return total - previous

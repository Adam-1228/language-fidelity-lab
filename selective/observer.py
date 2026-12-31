"""Only the supervisor has access to this channel. Job notices are not evidence."""
def classify(*, bound, started, code, fresh, valid, canceled, alive=False, checkpoint=False):
    if not bound:
        return "unknown"
    if not started:
        return "not_started"
    if alive and checkpoint and code is None:
        return "progress"
    if code is None:
        return "unknown"
    if code == 20 and canceled and checkpoint:
        return "canceled"
    if code != 0:
        return "failed"
    return "complete" if fresh and valid else "unknown"

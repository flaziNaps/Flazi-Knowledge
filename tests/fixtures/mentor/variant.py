# Synthetic P7 round 3 submission (learner role)
from collections import deque

def process(events):
    pending = deque()
    out = []
    for event in events:
        if event is None:
            out.append(pending.popleft() if pending else None)
        else:
            pending.append(event)
    return out

for events, expected in [([], []), ([None], [None]), (["a","b",None,"c",None,None], ["a","b","c"]), ([0,None,None], [0,None])]:
    actual = process(events)
    assert actual == expected
    print(events, actual)

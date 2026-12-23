import math
from collections import Counter, defaultdict
from statistics import median


def gold_accuracy(tasks, labels):
    """Share of gold tasks each expert got right."""
    truth = {t["task"]: t["truth"] for t in tasks if t["gold"]}
    right, seen = Counter(), Counter()
    for l in labels:
        if l["task"] in truth:
            seen[l["expert"]] += 1
            right[l["expert"]] += l["label"] == truth[l["task"]]
    return {e: right[e] / seen[e] for e in seen}


def agreement(labels):
    """How often each expert agrees with the others on the same task."""
    by_task = defaultdict(list)
    for l in labels:
        by_task[l["task"]].append(l)
    agree, total = Counter(), Counter()
    for ls in by_task.values():
        for a in ls:
            for b in ls:
                if a is not b:
                    total[a["expert"]] += 1
                    agree[a["expert"]] += a["label"] == b["label"]
    return {e: agree[e] / total[e] for e in total}


def flags(tasks, labels, min_gold=0.6, min_secs=60, max_share=0.8):
    """Reasons to review an expert: low gold accuracy, too fast, or one label for everything."""
    acc = gold_accuracy(tasks, labels)
    secs, used = defaultdict(list), defaultdict(Counter)
    for l in labels:
        secs[l["expert"]].append(l["secs"])
        used[l["expert"]][l["label"]] += 1
    out = {}
    for e in secs:
        why = []
        if acc.get(e, 1) < min_gold:
            why.append(f"gold accuracy {acc[e]:.0%}")
        if median(secs[e]) < min_secs:
            why.append(f"median {median(secs[e]):.0f}s per task")
        top = used[e].most_common(1)[0]
        if top[1] / sum(used[e].values()) > max_share:
            why.append(f"says '{top[0]}' {top[1] / sum(used[e].values()):.0%} of the time")
        if why:
            out[e] = why
    return out


def vote_weights(acc, flagged, n_labels=4):
    """Turn gold accuracy into a vote weight: log-odds of being right vs a random wrong label.
    A 90% expert counts far more than a 60% one; flagged experts count zero."""
    w = {}
    for e, a in acc.items():
        a = min(max(a, 0.3), 0.98)
        w[e] = 0.0 if e in flagged else max(math.log(a * (n_labels - 1) / (1 - a)), 0.0)
    return w


def consensus(labels, weights=None):
    """Majority vote; with weights, each expert's vote counts by how reliable they are."""
    votes = defaultdict(Counter)
    for l in labels:
        votes[l["task"]][l["label"]] += (weights or {}).get(l["expert"], 1.0)
    return {t: c.most_common(1)[0][0] for t, c in votes.items()}


def accuracy(result, tasks, only_non_gold=True):
    ts = [t for t in tasks if not (only_non_gold and t["gold"])]
    return sum(result[t["task"]] == t["truth"] for t in ts) / len(ts)

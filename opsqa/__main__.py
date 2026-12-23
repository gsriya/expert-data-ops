"""Run the full check on a simulated 600-task project and print the ops report."""
from .delivery import forecast
from .quality import accuracy, agreement, consensus, flags, gold_accuracy, vote_weights
from .simulate import make_project


def report(seed=7):
    tasks, labels = make_project(seed)
    acc, agr, fl = gold_accuracy(tasks, labels), agreement(labels), flags(tasks, labels)
    plain = consensus(labels)
    weighted = consensus(labels, vote_weights(acc, fl))
    out = ["# Ops report", "", "| expert | gold accuracy | agreement | flags |", "|---|---|---|---|"]
    for e in sorted(acc):
        out.append(f"| {e} | {acc[e]:.0%} | {agr[e]:.0%} | {'; '.join(fl.get(e, [])) or '-'} |")
    out += ["", f"Label accuracy on non-gold tasks: plain majority {accuracy(plain, tasks):.1%}, "
                f"after removing flagged experts and weighting votes by gold accuracy {accuracy(weighted, tasks):.1%}."]
    # delivery: 600 tasks due on day 12; the last 3 days slowed down
    f = forecast([60, 62, 58, 55, 50, 40, 38, 35], total=600, deadline_day=12)
    out += ["", f"Delivery: {f['done']}/600 done, pace {f['pace_per_day']}/day, finish day {f['finish_day']} "
                f"vs deadline day 12 -> {'on track' if f['on_track'] else 'AT RISK'} (need {f['pace_needed']}/day)."]
    return "\n".join(out)


if __name__ == "__main__":
    print(report())

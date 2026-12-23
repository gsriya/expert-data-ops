"""Make a realistic, seeded labelling project so every number in the README can be re-run.

Experts review model answers to professional questions and label each one
pass / fail_factual / fail_reasoning / fail_format. 10% of tasks are gold
(known answer). Two contributors behave badly: one always says "pass",
one rushes and answers at random.
"""
import random

LABELS = ["pass", "fail_factual", "fail_reasoning", "fail_format"]
TRUE_MIX = [0.45, 0.25, 0.2, 0.1]


def make_project(seed=7, n_tasks=600, per_task=3):
    rng = random.Random(seed)
    experts = {f"expert_{i:02d}": {"skill": rng.uniform(0.78, 0.95), "secs": rng.uniform(140, 260), "kind": "normal"}
               for i in range(1, 11)}
    experts["expert_11"] = {"skill": 0, "secs": 150, "kind": "always_pass"}
    experts["expert_12"] = {"skill": 0, "secs": 25, "kind": "rusher"}
    names = list(experts)
    tasks, labels = [], []
    for t in range(n_tasks):
        truth = rng.choices(LABELS, TRUE_MIX)[0]
        gold = rng.random() < 0.10
        tasks.append({"task": f"t{t:04d}", "truth": truth, "gold": gold, "day": t * 10 // n_tasks + 1})
        for name in rng.sample(names, per_task):
            e = experts[name]
            if e["kind"] == "always_pass":
                lab = "pass"
            elif e["kind"] == "rusher":
                lab = rng.choice(LABELS)
            else:
                lab = truth if rng.random() < e["skill"] else rng.choice([l for l in LABELS if l != truth])
            secs = max(5, rng.gauss(e["secs"], e["secs"] * 0.25))
            labels.append({"task": f"t{t:04d}", "expert": name, "label": lab, "secs": round(secs)})
    return tasks, labels

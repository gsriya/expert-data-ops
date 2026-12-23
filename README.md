# expert-data-ops

Small, tested tools for running an expert-labelling project for AI training data:
**catch unreliable contributors early, get better final labels from the same work,
and see if delivery is slipping before the deadline does.**

Pure Python (standard library only), so a project lead can run it on any export.

## The situation it models

Domain experts review model answers to professional questions and label each one
`pass`, `fail_factual`, `fail_reasoning` or `fail_format`. Each task gets 3 experts,
and about 10% of tasks are gold (the answer is already known). Most experts are good
(78–95% accurate). Two are not: one clicks `pass` on everything, one rushes and
answers at random. The simulation is seeded, so every number below can be re-run.

## What it does

| Check | How | Why it matters |
|---|---|---|
| Gold accuracy | share of hidden gold tasks each expert gets right | the most direct quality signal |
| Agreement | how often an expert matches co-labellers on the same task | works on tasks with no gold |
| Flags | gold accuracy < 60%, median time < 60 s per task, or one label > 80% of the time | names the problem so feedback is specific |
| Weighted consensus | drop flagged experts; weight the rest by the log-odds of their gold accuracy | better final labels with no extra labelling |
| Delivery forecast | recent 3-day pace vs work left and the deadline | raises "at risk" while there is time to act |

## Results (600 tasks, 1,800 labels, seed 7)

```
| expert    | gold accuracy | agreement | flags                                            |
| expert_03 | 94%           | 68%       | -                                                |
| expert_05 | 68%           | 58%       | -                                                |
| expert_11 | 56%           | 39%       | gold accuracy 56%; says 'pass' 100% of the time  |
| expert_12 | 39%           | 25%       | gold accuracy 39%; median 26s per task           |
(10 good experts in total; full table from `python -m opsqa`)

Label accuracy on non-gold tasks: plain majority 88.7%,
after removing flagged experts and weighting votes by gold accuracy 89.7%.

Delivery: 398/600 done, pace 37.7/day, finish day 14 vs deadline day 12
-> AT RISK (need 50.5/day).
```

- Both bad contributors are caught, each with a specific reason, and **no good expert is
  flagged**. The same holds on seeds 1–5.
- Weighted consensus beat plain majority on **every seed tried** (seeds 1–5 and 7), by
  0.7 to 4.5 points.
- The forecast shows why "we're 66% done" can hide a problem: the pace fell in the last
  three days, so the project needs about 50 tasks a day, not 38, to land on time.

## What I'd do with a flag in practice

1. Look at the expert's last 10 labels against gold before saying anything.
2. Give specific feedback ("3 of your last 10 gold tasks were factual errors marked pass").
3. Pause their new tasks if it repeats, and re-queue their recent work for review.
4. If many good experts miss the same gold task, the instructions are unclear: fix the
   guideline, not the people.

## Limitations

- Simulated data; real projects need the thresholds tuned to the domain and task length.
- With ~15 gold tasks per expert, accuracy is noisy (expert_05 scores 68% on gold although
  its true simulated accuracy is 85%), which is why the flag line is 60% and a flag starts a review,
  not a removal.
- Weighting uses gold accuracy only; a fuller model (Dawid-Skene) would also learn each
  expert's per-label confusions.

## Run it

```bash
pip install -r requirements.txt   # only pytest
pytest -q                         # 7 tests
python -m opsqa                   # prints the ops report
```

Built by [Sriya Gurrawar](https://github.com/gsriya), MSc Cloud Computing, University of East London.

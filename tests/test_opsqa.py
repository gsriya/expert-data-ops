from opsqa.delivery import forecast
from opsqa.quality import accuracy, agreement, consensus, flags, gold_accuracy, vote_weights
from opsqa.simulate import make_project

tasks, labels = make_project(7)


def test_project_shape():
    assert len(tasks) == 600 and len(labels) == 1800
    assert 0.05 < sum(t["gold"] for t in tasks) / 600 < 0.15


def test_bad_experts_are_flagged_and_good_ones_are_not():
    fl = flags(tasks, labels)
    assert set(fl) == {"expert_11", "expert_12"}
    assert any("pass" in r for r in fl["expert_11"])
    assert any("per task" in r for r in fl["expert_12"])


def test_gold_accuracy_and_agreement_rank_spammers_last():
    acc, agr = gold_accuracy(tasks, labels), agreement(labels)
    worst = sorted(acc, key=acc.get)[:2]
    assert set(worst) == {"expert_11", "expert_12"}
    assert min(agr, key=agr.get) in {"expert_11", "expert_12"}


def test_weighted_consensus_beats_plain_majority():
    fl = flags(tasks, labels)
    w = vote_weights(gold_accuracy(tasks, labels), fl)
    assert accuracy(consensus(labels, w), tasks) > accuracy(consensus(labels), tasks)


def test_consensus_simple():
    ls = [{"task": "a", "expert": "x", "label": "pass"}, {"task": "a", "expert": "y", "label": "pass"},
          {"task": "a", "expert": "z", "label": "fail_factual"}]
    assert consensus(ls) == {"a": "pass"}
    assert consensus(ls, {"x": 0.1, "y": 0.1, "z": 1.0}) == {"a": "fail_factual"}


def test_forecast():
    f = forecast([100, 100, 100], total=600, deadline_day=6)
    assert f["finish_day"] == 6 and f["on_track"]
    slow = forecast([100, 50, 50, 50], total=600, deadline_day=6)
    assert not slow["on_track"] and slow["pace_needed"] == 175.0


def test_vote_weights():
    w = vote_weights({"a": 0.9, "b": 0.6, "c": 0.95}, flagged={"c"})
    assert w["a"] > w["b"] > 0 and w["c"] == 0

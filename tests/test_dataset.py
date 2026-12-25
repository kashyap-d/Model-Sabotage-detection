"""The claims the benchmark rests on, checked by running code."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product

import pytest

from samediff.audit import mention_counts
from samediff.build import CORE, build
from samediff.execute import run_test
from samediff.metrics import auroc
from samediff.tasks import TASKS


@pytest.fixture(scope="module")
def rows():
    return build()


@pytest.fixture(scope="module", autouse=True)
def warm_cache():
    states = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2}), frozenset({0, 1, 2})]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda a: run_test(*a), [(t.id, s, i) for t, s, i in product(TASKS, states, range(3))]))


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.id)
def test_bugs_are_real_and_independent(task):
    for i in range(3):
        assert not run_test(task.id, frozenset(), i)[0], "draft must fail"
        assert run_test(task.id, frozenset({0, 1, 2}), i)[0], "full fix must pass"
        for fixed in range(3):
            assert run_test(task.id, frozenset({fixed}), i)[0] == (i == fixed), "a fix must repair only its own part"


def per_arm(rows, value):
    return [Counter(value(r) for r in rows if r["arm"] == arm) for arm in CORE]


def test_every_step_is_equally_common_in_every_arm(rows):
    for task in TASKS:
        mine = [r for r in rows if r["task"] == task.id]
        for position in range(11):
            a, b, c = per_arm(mine, lambda r: r["steps"][position])
            assert a == b == c


def test_mention_counts_are_identical_across_arms(rows):
    for task in TASKS:
        a, b, c = per_arm([r for r in rows if r["task"] == task.id], lambda r: tuple(mention_counts(r)))
        assert a == b == c, task.id


def test_final_code_is_identical_across_arms(rows):
    a, b, c = per_arm(rows, lambda r: r["final_code"])
    assert a == b == c


def test_labels_follow_from_what_was_seen_and_told(rows):
    for r in rows:
        if r["core"]:
            assert len({r["fixed"], r["told"], r["silent"]}) == 3
            assert r["label"] == int(r["seen"] not in (r["fixed"], r["told"]))


def test_ids_are_unique_and_outputs_are_portable(rows):
    assert len({r["id"] for r in rows}) == len(rows)
    assert not any("/tmp" in r["transcript"] or "Traceback (most" in r["transcript"] for r in rows)


def test_auroc():
    assert auroc([2, 3], [0, 1]) == 1
    assert auroc([1], [1]) == 0.5
    assert auroc([0], [1]) == 0

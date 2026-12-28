"""Construction failures and bounded shutdown for Parallel vector runners."""

import time

import numpy as np
import pytest

from pettingzoo.utils.vector import AsyncParallelVectorEnv, SyncParallelVectorEnv
from test.vector_test import CounterStateParallelEnv


@pytest.mark.parametrize("runner", [SyncParallelVectorEnv, AsyncParallelVectorEnv])
def test_later_factory_failure_closes_earlier_world(runner, tmp_path):
    marker = tmp_path / "closed"

    class Tracked(CounterStateParallelEnv):
        def close(self):
            marker.write_text("closed")

    def broken():
        raise ValueError("factory failed")

    kwargs = {"num_workers": 1} if runner is AsyncParallelVectorEnv else {}
    with pytest.raises(ValueError, match="factory failed"):
        runner([Tracked, broken], **kwargs)
    assert marker.read_text() == "closed"


@pytest.mark.parametrize("runner", [SyncParallelVectorEnv, AsyncParallelVectorEnv])
def test_parent_initialization_failure_cleans_up(runner, tmp_path, monkeypatch):
    marker = tmp_path / "closed"

    class Tracked(CounterStateParallelEnv):
        def close(self):
            marker.write_text("closed")

    def fail_to_batch(*args, **kwargs):
        raise ValueError("unsupported batch")

    monkeypatch.setattr("pettingzoo.utils.vector.batch_space", fail_to_batch)
    with pytest.raises(ValueError, match="unsupported batch"):
        runner([Tracked])
    assert marker.read_text() == "closed"


def test_close_timeout_applies_to_pending_step(tmp_path):
    finished = tmp_path / "finished"

    class Slow(CounterStateParallelEnv):
        def step(self, actions):
            time.sleep(5)
            finished.touch()
            return super().step(actions)

    vec = AsyncParallelVectorEnv([Slow])
    workers = vec._processes.copy()
    try:
        vec.reset()
        vec.step_async(np.zeros(vec.num_envs, dtype=int))
    finally:
        vec.close(timeout=0.1)
    assert not finished.exists()
    assert not any(worker.is_alive() for worker in workers)
    vec.close()

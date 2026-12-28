from pathlib import Path
from runpy import run_path

import numpy as np
import pytest
from gymnasium.spaces import Box


def test_pistonball_uses_a_512_feature_encoder(monkeypatch):
    ray = pytest.importorskip("ray")
    torch = pytest.importorskip("torch")
    from ray import tune
    from ray.rllib.algorithms.ppo import PPOConfig
    from ray.rllib.algorithms.ppo.ppo_catalog import PPOCatalog
    from ray.rllib.core.columns import Columns
    from ray.rllib.core.models.base import ENCODER_OUT
    from ray.tune import registry

    tune_config = {}

    def capture_run(_algorithm, **kwargs):
        tune_config.update(kwargs["config"])

    monkeypatch.setattr(ray, "init", lambda: None)
    monkeypatch.setattr(tune, "run", capture_run)
    monkeypatch.setattr(registry, "register_env", lambda _name, _factory: None)
    tutorial = (
        Path(__file__).resolve().parents[1]
        / "tutorials"
        / "Ray"
        / "rllib_pistonball.py"
    )
    module = run_path(str(tutorial), run_name="__main__")

    # Check the training factory too. A valid shape can still hide frozen pixels.
    env = module["env_creator"]({})
    try:
        obs, _ = env.reset(seed=0)
        assert len(obs) == 20
        assert all(env.observation_space(a).contains(x) for a, x in obs.items())
        first = np.stack([x[..., -1] for x in obs.values()])
        actions = {a: np.ones(1, dtype=np.float32) for a in obs}
        for _ in range(4):
            obs, *_ = env.step(actions)
        assert not np.array_equal(first, np.stack([x[..., -1] for x in obs.values()]))
    finally:
        env.close()

    config = PPOConfig.from_dict(tune_config)
    catalog = PPOCatalog(
        observation_space=Box(0.0, 1.0, shape=(84, 84, 3)),
        action_space=Box(-1.0, 1.0, shape=(1,)),
        model_config_dict=config.model_config,
    )
    encoder = catalog.build_actor_critic_encoder(framework="torch")
    with torch.no_grad():
        encoded = encoder({Columns.OBS: torch.zeros((1, 84, 84, 3))})[ENCODER_OUT]

    assert encoded["actor"].shape == (1, 512)
    assert encoded["critic"].shape == (1, 512)

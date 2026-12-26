from pathlib import Path
from runpy import run_path

import pytest
from gymnasium.spaces import Box


def test_pistonball_uses_a_512_feature_encoder(monkeypatch):
    ray = pytest.importorskip("ray")
    torch = pytest.importorskip("torch")
    pytest.importorskip("supersuit")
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
    run_path(str(tutorial), run_name="__main__")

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

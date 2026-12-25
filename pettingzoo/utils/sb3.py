"""Optional Stable-Baselines3 integration for shared-policy training."""

from __future__ import annotations

import numpy as np
from stable_baselines3.common.vec_env import VecEnv

from pettingzoo.utils.vector import SyncParallelVectorEnv


def _slot_info(infos, index):
    """Unbatch Gymnasium's masked dictionaries, skipping world-level state."""
    return {
        key: _slot_info(value, index) if isinstance(value, dict) else value[index]
        for key, value in infos.items()
        if not key.startswith("_") and key != "final_state" and infos[f"_{key}"][index]
    }


class SB3ParallelVecEnv(VecEnv):
    """Expose one SB3 slot per agent, grouped by synchronous world.

    Pass factories for homogeneous Parallel environments whose agents finish
    together. Use BlackDeathParallelV4 for agents that can leave early.
    """

    def __init__(self, env_fns):
        self.vector = SyncParallelVectorEnv(env_fns)
        super().__init__(
            self.vector.num_envs,
            self.vector.single_observation_space,
            self.vector.single_action_space,
        )

    def reset(self):
        if any(self._options):
            raise NotImplementedError("Per-agent reset options are not supported")
        obs, infos = self.vector.reset(seed=self._seeds[0])
        self._reset_seeds()
        self.reset_infos = [_slot_info(infos, i) for i in range(self.num_envs)]
        return obs

    def step_async(self, actions):
        self.actions = actions

    def step_wait(self):
        obs, rewards, terminated, truncated, infos = self.vector.step(self.actions)
        dones = np.logical_or(terminated, truncated)
        results = []
        for i, done in enumerate(dones):
            info = _slot_info(infos, i)
            if done:
                # Same-step autoreset returns the next observation in obs.
                terminal = info.pop("final_obs")
                final_info = info.pop("final_info", {})
                self.reset_infos[i] = info
                info = final_info
                info["terminal_observation"] = terminal
            info["TimeLimit.truncated"] = bool(truncated[i] and not terminated[i])
            results.append(info)
        return obs, rewards, dones, results

    def close(self):
        self.vector.close()

    def _worlds(self, indices):
        for index in self._get_indices(indices):
            yield self.vector.envs[index // self.vector.agents_per_world]

    def get_attr(self, attr_name, indices=None):
        return [getattr(env, attr_name) for env in self._worlds(indices)]

    def set_attr(self, attr_name, value, indices=None):
        for env in self._worlds(indices):
            setattr(env, attr_name, value)

    def env_method(self, method_name, *method_args, indices=None, **method_kwargs):
        return [
            getattr(env, method_name)(*method_args, **method_kwargs)
            for env in self._worlds(indices)
        ]

    def env_is_wrapped(self, wrapper_class, indices=None):
        # These slots are ParallelEnv agents, without Gymnasium wrappers.
        return [False for _ in self._get_indices(indices)]

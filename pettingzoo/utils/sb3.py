"""Optional Stable-Baselines3 integration for shared-policy training."""

from __future__ import annotations

import numpy as np
from stable_baselines3.common.vec_env import VecEnv

from pettingzoo.utils.vector import AsyncParallelVectorEnv, SyncParallelVectorEnv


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
    By default games run in the current process. Set num_workers above one
    to distribute games across spawned workers. Guard the training entry
    point with ``if __name__ == "__main__":`` when using workers.
    """

    def __init__(self, env_fns, *, num_workers: int = 1):
        self.vector = (
            SyncParallelVectorEnv(env_fns)
            if num_workers == 1
            else AsyncParallelVectorEnv(env_fns, num_workers=num_workers)
        )
        self._pending_step = False
        super().__init__(
            self.vector.num_envs,
            self.vector.single_observation_space,
            self.vector.single_action_space,
        )

    def reset(self):
        if any(self._options):
            raise NotImplementedError("Per-agent reset options are not supported")
        if self._pending_step:
            # SB3 allows reset to cancel an outstanding step. Drain its replies
            # before sending the reset command to the workers.
            self._pending_step = False
            self.vector.step_wait()
        obs, infos = self.vector.reset(seed=self._seeds[0])
        self._reset_seeds()
        self.reset_infos = [_slot_info(infos, i) for i in range(self.num_envs)]
        return obs

    def step_async(self, actions):
        if isinstance(self.vector, AsyncParallelVectorEnv):
            self.vector.step_async(actions)
            self._pending_step = True
        else:
            self.actions = actions

    def step_wait(self):
        if isinstance(self.vector, AsyncParallelVectorEnv):
            self._pending_step = False
            obs, rewards, terminated, truncated, infos = self.vector.step_wait()
        else:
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

    def _world_indices(self, indices):
        return [
            index // self.vector.agents_per_world
            for index in self._get_indices(indices)
        ]

    def get_attr(self, attr_name, indices=None):
        worlds = self._world_indices(indices)
        if isinstance(self.vector, SyncParallelVectorEnv):
            return [getattr(self.vector.envs[i], attr_name) for i in worlds]
        return self.vector.get_attr(attr_name, world_indices=worlds)

    def set_attr(self, attr_name, value, indices=None):
        self.vector.call(
            "__setattr__", attr_name, value, world_indices=self._world_indices(indices)
        )

    def env_method(self, method_name, *method_args, indices=None, **method_kwargs):
        return self.vector.call(
            method_name,
            *method_args,
            world_indices=self._world_indices(indices),
            **method_kwargs,
        )

    def env_is_wrapped(self, wrapper_class, indices=None):
        # These slots are ParallelEnv agents, without Gymnasium wrappers.
        return [False for _ in self._get_indices(indices)]

---
title: "SB3: PPO for Knights-Archers-Zombies"
---

# SB3: PPO for Knights-Archers-Zombies

This tutorial shows how to train agents using [Proximal Policy Optimization](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html) (PPO) on the [Knights-Archers-Zombies](/environments/butterfly/knights_archers_zombies/) environment using the [Parallel API](/api/parallel/) for training and the [AEC API](/api/aec/) for evaluation.

`SB3ParallelVecEnv` runs eight games synchronously. Each game contributes one [SB3 vector slot](https://stable-baselines3.readthedocs.io/en/master/guide/vec_envs.html) per agent, so all agents train the same policy. Wrap each game in `BlackDeathParallelV4` to keep those slots stable. Agents that leave early receive blank observations and zero rewards on subsequent steps until the game ends.

Evaluation plays every game to completion, including turns after the first agent leaves. It reports mean reward per agent per game.

After training and evaluation, this script will launch a demo game using human rendering. Trained models are saved and loaded from disk (see SB3's [model saving documentation](https://stable-baselines3.readthedocs.io/en/master/guide/save_format.html)).

The example uses an MLP with `obs_method="vector"`. For a CNN, set `obs_method="image"`. Both training and evaluation select the blue channel, resize each frame to 84 × 84 pixels and stack three frames in image mode.

## Environment Setup
To follow this tutorial, you will need to install the dependencies shown below. It is recommended to use a newly-created virtual environment to avoid dependency conflicts.
```{eval-rst}
.. literalinclude:: ../../../tutorials/SB3/kaz/requirements.txt
   :language: text
```

## Code
The following code should run without any issues. The comments are designed to help you understand how to use PettingZoo with SB3. If you have any questions, please feel free to ask in the [Discord server](https://discord.gg/nhvKkYa6qX).

### Training and Evaluation

```{eval-rst}
.. literalinclude:: ../../../tutorials/SB3/kaz/sb3_kaz_vector.py
   :language: python
```

### Evolved Vector-Policy Demo

```{eval-rst}
.. figure:: kaz_evolved_policy.gif
   :align: center
   :height: 400px

   A lightweight vector-observation policy playing Knights-Archers-Zombies.
```

For a fast, reproducible policy baseline, the script below uses the
`vector-masked` observation, runs a small grid search over interpretable aiming
parameters, predicts arrow/zombie interception points, evaluates the tuned
policy against a random baseline, and can render an episode as a GIF.

On the default demo configuration below (`max_cycles=900`, `max_zombies=10`),
the tuned policy averaged `43.7` total reward over seeds 0-49, compared with
`2.4` for seeded random actions. Pass `--search` to repeat the small parameter
sweep before evaluation.

```bash
python tutorials/SB3/kaz/evolved_kaz_policy.py \
    --episodes 50 \
    --max-cycles 900 \
    --max-zombies 10 \
    --render-gif docs/tutorials/sb3/kaz_evolved_policy.gif \
    --gif-seed 1
```

```{eval-rst}
.. literalinclude:: ../../../tutorials/SB3/kaz/evolved_kaz_policy.py
   :language: python
```

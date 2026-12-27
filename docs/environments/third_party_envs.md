---
title: "Third Party Environments"
layout: "links"
firstpage:
lastpage:
---

# Third-Party Environments

*These environments are not maintained by Farama Foundation and, as such, cannot be guaranteed to function as intended.*

## Environments using the latest versions of PettingZoo
*Due to a very recent major release of PettingZoo, there are currently few contributed third-party environments. If you'd like to contribute one, please reach out on [Discord](https://discord.gg/nHg2JRN489).*

### [gfootball-gymnasium-pettingzoo](https://github.com/xihuai18/gfootball-gymnasium-pettingzoo)
[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.24.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/xihuai18/gfootball-gymnasium-pettingzoo)]()

Google Research Football ([GRF](https://github.com/google-research/football)) with Gymnasium and PettingZoo Compatibility.

(smac-and-smacv2-with-latest-pettingzoo-apis)=
### [SMAC and SMACv2](https://github.com/xihuai18/SMAC-PettingZoo)
[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-%3E%3D1.24.3-blue)](https://github.com/xihuai18/SMAC-PettingZoo/blob/08434598359a3e8f013fde1b88c3d06f4c304b6c/setup.py)
[![GitHub stars](https://img.shields.io/github/stars/xihuai18/SMAC-PettingZoo)](https://github.com/xihuai18/SMAC-PettingZoo)

[SMAC](https://github.com/oxwhirl/smac) and [SMACv2](https://github.com/oxwhirl/smacv2) wrappers for the PettingZoo Parallel API. The integration declares `pettingzoo>=1.24.3`.

**Installation check (2026-10-23):** With Python 3.12.3 and PettingZoo 1.27.0, a non-editable wheel built from integration commit [0843459](https://github.com/xihuai18/SMAC-PettingZoo/commit/08434598359a3e8f013fde1b88c3d06f4c304b6c) contained no wrapper modules. Both wrapper imports failed with `ModuleNotFoundError`. See the [upstream packaging issue](https://github.com/xihuai18/SMAC-PettingZoo/issues/2) for reproduction steps and status. This is a packaging failure; runtime compatibility with PettingZoo 1.27.0 remains unverified. No SMAC or SMACv2 reset/step checks ran.

### [Sumo-RL](https://github.com/LucasAlegre/sumo-rl)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.2-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/LucasAlegre/sumo-rl)]()

PettingZoo (and Gymnasium) wrappers for the widely used [SUMO](https://github.com/eclipse/sumo) traffic simulation.


### [POGEMA](https://github.com/AIRI-Institute/pogema)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/AIRI-Institute/pogema)]()

[Partially-Observable Grid Environment for Multiple Agents](https://github.com/AIRI-Institute/pogema) (POGEMA) is a grid-based environment that was specifically designed to be flexible, tunable and scalable.


### [Racecar Gym](https://github.com/axelbr/racecar_gym)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.4-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/axelbr/racecar_gym)]()

A multi-agent racing environment for a miniature, [F1Tenth](https://f1tenth.org/)-like racecar using the Bullet physics engine with [PyBullet](https://github.com/bulletphysics/bullet3).


### [Teamfight Tactics MuZero Agent](https://github.com/silverlight6/TFTMuZeroAgent)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/silverlight6/TFTMuZeroAgent)]()

Using [Google DeepMind](https://www.deepmind.com/)'s [MuZero](https://en.wikipedia.org/wiki/MuZero) algorithm to learn to play [Teamfight Tactics](https://teamfighttactics.leagueoflegends.com/en-us/), an auto chess game made by [Riot games](https://www.riotgames.com/en).

### [CookingZoo](https://github.com/DavidRother/gym-cooking)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.23.0-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/DavidRother/gym-cooking)]()

CookingZoo: a gym-cooking derivative to simulate a complex cooking environment.

### [Box Jump](https://github.com/zzbuzzard/boxjump)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.24.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/zzbuzzard/boxjump)]()

Box Jump is a fully co-operative, 2D physics-based MARL environment in which agents jump on top of each other to build a tower.

### [Crazy-RL](https://github.com/ffelten/CrazyRL)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/ffelten/CrazyRL)]()

A library for doing reinforcement learning using [Crazyflie](https://www.bitcraze.io/products/crazyflie-2-1/) drones.

### [DSSE: Drone Swarm Search Environment](https://github.com/pfeinsper/drone-swarm-search)
[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
![GitHub stars](https://img.shields.io/github/stars/pfeinsper/drone-swarm-search)

A single and multi-agent environment to train swarms of drones for maritime search.

### [PettingZoo Dilemma Envs](https://github.com/tianyu-z/pettingzoo_dilemma_envs)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/tianyu-z/pettingzoo_dilemma_envs)]()

PettingZoo environments for classic game theory problems: [Prisoner's Dilemma](https://en.wikipedia.org/wiki/Prisoner%27s_dilemma), [Samaritan's Dilemma](https://en.wikipedia.org/wiki/Samaritan%27s_dilemma), [Stag Hunt](https://en.wikipedia.org/wiki/Stag_hunt), [Chicken](https://en.wikipedia.org/wiki/Chicken_(game)) and [Matching Pennies](https://en.wikipedia.org/wiki/Matching_pennies).


### [PettingZoo Dilemmas](https://github.com/mrochk/pettingzoo-dilemmas)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/mrochk/pettingzoo-dilemmas)]()

Another implementation of PettingZoo environments for classic game theory problems such as [Prisoner's Dilemma](https://en.wikipedia.org/wiki/Prisoner%27s_dilemma), [Stag Hunt](https://en.wikipedia.org/wiki/Stag_hunt) and [Matching Pennies](https://en.wikipedia.org/wiki/Matching_pennies). User can also create its own custom matrix game easily by providing a reward matrix.


### [Breakout-Clone](https://github.com/SethCram/Breakout-Clone)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.1-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/SethCram/Breakout-Clone)]()

Modernized clone of the [Breakout](https://en.wikipedia.org/wiki/Breakout_(video_game)) arcade game, using [Unity](https://unity.com/) game engine and PettingZoo.
* Online playable game (using [Unity WebGL](https://docs.unity3d.com/2020.1/Documentation/Manual/webgl-gettingstarted.html) and [Unity ML-Agents](https://unity.com/products/machine-learning-agents)): [link](https://sethcram.weebly.com/breakout-clone.html), [tutorial](https://www.youtube.com/watch?v=zPFU30tbyKs)

### [Carla Gym](https://github.com/johnMinelli/carla-gym/)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.23.0-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/johnMinelli/carla-gym)]()

PettingZoo interface for CARLA Autonomous Driving simulator.

### [MATS Gym](https://github.com/AutonomousDrivingExaminer/mats-gym)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.23.0-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/AutonomousDrivingExaminer/mats-gym)]()

A multi-agent traffic scenario environment for CARLA that supports [ScenarioRunner](https://github.com/carla-simulator/scenario_runner), [OpenScenario](https://www.asam.net/standards/detail/openscenario/) and [Scenic](https://github.com/BerkeleyLearnVerify/Scenic) scenario descriptions. It is also compatible with the [CARLA Autonomous Driving Challenge](https://leaderboard.carla.org/challenge/).

### [Fanorona AEC](https://github.com/AbhijeetKrishnan/fanorona-aec)
[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.23.1-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/AbhijeetKrishnan/fanorona-aec)]()

Implementation of the board game *Fanorona*.

### [Gobblet-RL](https://github.com/elliottower/gobblet-rl)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/elliottower/gobblet-rl)]()

Interactive PettingZoo implementation of the [Gobblet](https://en.wikipedia.org/wiki/Gobblet) board game.
* Online game demo (using [Pygame WebAssembly](https://github.com/pygame-web)): [link](https://elliottower.github.io/gobblet-rl/), [tutorial](https://github.com/elliottower/gobblet-rl/blob/main/tutorials/WebAssembly/web_assembly.md)

### [Cathedral-RL](https://github.com/elliottower/cathedral-rl)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/elliottower/cathedral-rl)]()

Interactive PettingZoo implementation of the [Cathedral](https://en.wikipedia.org/wiki/Cathedral_(board_game)) board game.

### [Interactive Connect Four](https://huggingface.co/spaces/ClementBM/connectfour)
[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.22.4-blue)]()
[![HuggingFace likes](https://img.shields.io/badge/stars-_2-blue)]()

 Play [Connect Four](/environments/classic/connect_four/) in real-time against an [RLlib](https://docs.ray.io/en/latest/rllib/index.html) agent trained via self-play and PPO.
* Online game demo (using [Gradio](https://www.gradio.app/) and [HuggingFace Spaces](https://huggingface.co/docs/hub/spaces-overview)): [link](https://huggingface.co/spaces/ClementBM/connectfour), [tutorial](https://clementbm.github.io/project/2023/03/29/reinforcement-learning-connect-four-rllib.html)

### [Coup](https://github.com/ivomac/pettingzoo-coup)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.25.0-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/ivomac/pettingzoo-coup)]()

Implementation of the card game [Coup](https://en.wikipedia.org/wiki/Coup_(card_game)).

### [Drone Swarm RL (AirSim + SB3)](https://github.com/Lauqz/Drone-Swarm-RL-airsim-sb3)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.23.1-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/Lauqz/Drone-Swarm-RL-airsim-sb3)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/Lauqz/Drone-Swarm-RL-airsim-sb3)]()

Vision-based quadrotor swarm navigation in [AirSim](https://github.com/microsoft/AirSim) and Unreal Engine 4, wrapped as a PettingZoo Parallel environment and trained with SuperSuit and Stable-Baselines3. Each drone observes a forward RGB frame plus its own position, and learns decentralized navigation through cluttered static, dynamic and forest scenes.

### [GridHunt](https://github.com/ajuanijustus/gridhunt)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-%3E%3D1.24.2-blue)](https://github.com/ajuanijustus/gridhunt/blob/main/pyproject.toml)
[![GitHub stars](https://img.shields.io/github/stars/ajuanijustus/gridhunt)](https://github.com/ajuanijustus/gridhunt)

Heterogeneous predator-prey environments for multi-agent RL and human-agent teaming. Eight Parallel API scenarios (stag hunts, role specialisation, land and sea, swarms of ten predators) where agents differ in speed, vision and the terrain they can enter, registered with `pettingzoo.make` on PettingZoo 1.27 or later. It ships IPPO, MAPPO and HAPPO benchmark results, pretrained teams that run with NumPy alone, and a toolkit for running human-agent teaming studies. Install with `pip install gridhunt`; see the [documentation](https://ajuanijustus.github.io/gridhunt/).

### [Chinese Checkers](https://github.com/masarwy/SternhalmaEnv/tree/main)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.24.3-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/masarwy/SternhalmaEnv)]()

Implementation of the game [Chinese Checkers](https://en.wikipedia.org/wiki/Chinese_checkers).

### [Victris Arena](https://github.com/Victris-AI/victris-arena-sdk/tree/main/python)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-%3E%3D1.24-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/Victris-AI/victris-arena-sdk)]()

A tile-based 1v1 fighting game with fog of war, a shrinking zone and pickups. `ArenaParallelEnv` is a two-agent Parallel API environment for self-play: both fighters act every tick, their turns resolve together, and each agent's info carries its action mask. It runs the same match code as the game's [public ranked ladder](https://victrisarena.com), where trained policies can play rated matches against other people's bots. Install with `pip install "victris-arena-sim[pettingzoo]"` (MIT).


### [tradefloor](https://github.com/simoncoombes/tradefloor)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.28.0-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/simoncoombes/tradefloor)]()

A simulated stock market in which each company has a limit order book and an economy runs underneath. `tradefloor.marl.MarketEnv` is a Parallel environment with several trading accounts in one market: every agent chooses before any executes, their orders fill against the same books in a seeded order, so one agent's buying moves the price the next one pays, and each seed replays exactly. Install with `pip install "tradefloor[rl]" pettingzoo`.


### [SECOND STRIKE](https://github.com/KyleClouthier/secondstrike-envs)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-%3E%3D1.24-blue)]()
[![GitHub stars](https://img.shields.io/github/stars/KyleClouthier/secondstrike-envs)]()

A real-time world war on a map of the real Earth for LLM agents, as a PettingZoo Parallel environment. Several agents each command a nation in one shared war, against each other and 42 AI nations: they expand, make and break pacts, negotiate in natural language and decide whether to use nuclear weapons under a shared doomsday clock. Observations and actions are JSON text, and rewards come from the game server's record of the war (land held, survival, pacts kept, whether the agent ended the world).

___

## Environments using older versions of PettingZoo
*The following environments use a now-depreciated API design for PettingZoo, so may be more difficult to use.*

### [Neural MMO](https://github.com/jsuarez5341/neural-mmo)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.19.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/jsuarez5341/neural-mmo)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/jsuarez5341/neural-mmo)]()

Massively multiagent environment, inspired by Massively Multiplayer Online (MMO) role-playing games.


### [Sequential Social Dilemma Games](https://github.com/eugenevinitsky/sequential_social_dilemma_games)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.13.1-red)]()
[![GitHub stars](https://img.shields.io/github/stars/eugenevinitsky/sequential_social_dilemma_games)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/eugenevinitsky/sequential_social_dilemma_games)]()

An open-source implementation of DeepMind's Sequential Social Dilemma (SSD) multi-agent game-theoretic environments [[1]](https://arxiv.org/abs/1702.03037).
* Note: DeepMind's recently released [Meltingpot](https://github.com/deepmind/meltingpot) includes these scenarios and many more, and can be used with PettingZoo via a [Shimmy](http://shimmy.farama.org/) conversion wrapper.


### [Kaggle Environments](https://github.com/Kaggle/kaggle-environments)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.12.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/Kaggle/kaggle-environments)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/Kaggle/kaggle-environments)]()

Environments for [Kaggle](https://www.kaggle.com/) machine learning challenges.


### [cogment-verse](https://github.com/cogment/cogment-verse)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.18.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/cogment/cogment-verse)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/cogment/cogment-verse)]()

Library of Environments, Human Actor UIs and Agent implementation for Human In the Loop Learning & Reinforcement Learning.


### [Stone Ground Hearth Battles](https://github.com/JDBumgardner/stone_ground_hearth_battles)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.4.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/JDBumgardner/stone_ground_hearth_battles)]()
![GitHub last commit](https://img.shields.io/github/last-commit/JDBumgardner/stone_ground_hearth_battles)

Simulator and environments for [Blizzard](https://www.blizzard.com/en-us/)'s popular card game [Hearthstone Grounds](https://hearthstone.blizzard.com/en-us/battlegrounds/), including bots and human-interaction.


### [Cyber Operations Research Gym](https://github.com/cage-challenge/CybORG)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.19.2-red)]()
[![GitHub stars](https://img.shields.io/github/stars/cage-challenge/CybORG)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/cage-challenge/CybORG)]()

A cyber-security research environment for training and development of security human and autonomous agents.


### [conflict_rez](https://github.com/XuShenLZ/conflict_rez)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.19.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/XuShenLZ/conflict_rez)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/XuShenLZ/conflict_rez)]()

Conflict resolution for multiple vehicles in confined spaces.


### [pz-battlesnake](https://github.com/DaBultz/pz-battlesnake)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.19.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/DaBultz/pz-battlesnake)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/DaBultz/pz-battlesnake)]()

PettingZoo environment for online multi-player game [Battlesnake](https://play.battlesnake.com/).


### [BomberManAI](https://github.com/NaIwo/BomberManAI)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.16.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/NaIwo/BomberManAI)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/NaIwo/BomberManAI)]()

Environment with a simplified version of the video game *BomberMan*.

### [Galaga AI](https://github.com/SonicKurt/Galaga-AI)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.15.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/SonicKurt/Galaga-AI)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/SonicKurt/Galaga-AI)]()

Implementation of the [Galaga](https://en.wikipedia.org/wiki/Galaga) arcade game using [Unity](https://unity.com/) game engine and [Unity ML-Agents](https://unity.com/products/machine-learning-agents).


### [skyjo_rl](https://github.com/michaelfeil/skyjo_rl)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.14.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/michaelfeil/skyjo_rl)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/michaelfeil/skyjo_rl)]()

Implementation of the board game *SkyJo*.


### [Mu Torere](https://github.com/Aroksak/MuTorere)

[![PettingZoo version dependency](https://img.shields.io/badge/PettingZoo-v1.14.0-red)]()
[![GitHub stars](https://img.shields.io/github/stars/Aroksak/MuTorere)]()
[![GitHub last commit](https://img.shields.io/github/last-commit/DaBultz/pz-battlesnake)]()

Implementation of the board game *Mū tōrere* from New Zealand.


___

[//]: # (https://github.com/quantumiracle/MARS: WIP, not released yet )

[//]: # (## StarCraft Multi-Agent Challenge &#40;high priority fix&#41;)

[//]: # ([https://github.com/oxwhirl/smac]&#40;https://github.com/oxwhirl/smac&#41;)

[//]: # ()
[//]: # (Collection of widely used StarCraft2 based cooperative environments.)


[//]: # ()
[//]: # (## Hearthstone Battlegrounds Simulator &#40;not vc, will break&#41;)

[//]: # ([https://github.com/JDBumgardner/stone_ground_hearth_battles]&#40;https://github.com/JDBumgardner/stone_ground_hearth_battles&#41;)

[//]: # ()
[//]: # (PettingZoo environment wrapper for Blizzard's Hearthstone game.)

[//]: # ()
[//]: # (## Longroad Envs &#40;not vc, will break&#41;)

[//]: # ([https://github.com/grzPat/longroad-envs]&#40;https://github.com/grzPat/longroad-envs&#41;)

[//]: # ()
[//]: # (Multi-Agent traffic control environments.)

[//]: # ()
[//]: # ()
[//]: # (## PZ Dilemma &#40;not vc, will break&#41;)

[//]: # ([https://github.com/arjun-prakash/pz_dilemma]&#40;https://github.com/arjun-prakash/pz_dilemma&#41;)

[//]: # ()
[//]: # (Collection of prisoner's dilemma games as PettingZoo environments)

[//]: # ()
[//]: # (## Ants &#40;just an env, pre term/trunc style&#41;)

[//]: # ([https://github.com/chorsch/ants]&#40;https://github.com/chorsch/ants&#41;)

[//]: # ()
[//]: # (Simplified simulation of an ant colony)

[//]: # ()
[//]: # (## Generalized Rock Paper Scissors &#40;old fork&#41;)

[//]: # ([https://github.com/afozk95/PettingZoo/tree/add_generalized_rps]&#40;https://github.com/afozk95/PettingZoo/tree/add_generalized_rps&#41;)

[//]: # ()
[//]: # (More general n-players form of the Rock Paper Scissors environments in PettingZoo)

[//]: # ()
[//]: # (## PZ Risk &#40;no deps&#41;)

[//]: # ([https://github.com/mahi97/pz_risk]&#40;https://github.com/mahi97/pz_risk&#41;)

[//]: # ()
[//]: # (Implementation of the Risk board game as a PettingZoo environment)

[//]: # (## Sequential Social Delima Games &#40;will break&#41;)

[//]: # ([https://github.com/eugenevinitsky/sequential_social_dilemma_games/pull/197]&#40;https://github.com/eugenevinitsky/sequential_social_dilemma_games/pull/197&#41;)

[//]: # ()
[//]: # (Set of two environments with numerous multi-agent equilibria popular with researchers)

[//]: # (## SNIM &#40;deleted&#41;)

[//]: # ([https://github.com/qihuazhong/SNIM/blob/main/snim/envs.py]&#40;https://github.com/qihuazhong/SNIM/blob/main/snim/envs.py&#41;)

[//]: # ()
[//]: # (PettingZoo based supply chain management environment)

[//]: # ()
[//]: # (## CityLearn &#40;not vc, unreachable&#41;)

[//]: # ()
[//]: # ([https://github.com/apigott/CityLearn]&#40;https://github.com/apigott/CityLearn&#41;)
[//]: # ()
[//]: # (PettingZoo environments for city grid power management, based on the CityLearn simulator.)

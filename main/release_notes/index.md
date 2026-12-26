# Release Notes

## Unreleased

Preprocessing is available from `pettingzoo.wrappers`. Use `pettingzoo.utils.vector` to batch Parallel games and the optional `pettingzoo.utils.sb3` adapter for shared-policy training. The [migration guide](../api/wrappers/supersuit_wrappers.md) maps the SuperSuit functions, explains changes to action scaling and frame padding, and lists discontinued adapters.

## Published releases

### PettingZoo 1.28.0

*Released on 2026-11-30 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.28.0) - [PyPI](https://pypi.org/project/pettingzoo/1.28.0/)*

#### PettingZoo 1.28.0 release note

This release adds native PettingZoo ports of selected SuperSuit wrappers for observation preprocessing, action handling, reward clipping, and more. It also adds a configurable center obstacle to Pursuit, updates Multiwalker to `multiwalker_v10` to fix its time-limit signals, and raises the minimum supported Python version to 3.11.

#### Breaking changes

- Dropped Python 3.10 support. The minimum supported Python version is now 3.11. (#1508)
- Updated Multiwalker to `multiwalker_v10` to correct how it signals episode time limits. Update imports and environment IDs that reference `multiwalker_v9`. (#1499)

#### New features and improvements

- Added native observation wrappers for agent indicators, dtype conversion, reshaping, color reduction, and rescaling. (#1425, #1426, #1427, #1428, #1429)
- Added native observation wrappers for max observations, padding, frame stacking, flattening, and observation delay. (#1430, #1433, #1490, #1509, #1513)
- Added native wrappers for sticky actions, action scaling, action-space padding, and frame skipping. (#1431, #1432, #1488, #1505)
- Added native wrappers that replace NaN actions with zeros, no-ops, or random actions. (#1487, #1491, #1492)
- Added native reward clipping and Parallel black-death wrappers. Extended `ClipOutOfBoundsWrapper` to support Parallel environments. (#1448, #1493, #1489)
- Made the size of Pursuit’s center obstacle configurable. (#1393)

#### Bug fixes

- Allowed non-string agent IDs in `aec_to_parallel` and fixed empty step results in turn-based Parallel conversions. (#1528, #1452)
- Corrected rewards for drawn Go games and preserved Tic-Tac-Toe state when copying the environment. (#1536, #1424)
- Preserved recorded video frames when renderers reuse their output buffers and simplified error reporting when `RecordVideo` cannot be constructed. (#1537, #1422)
- Fixed saving single-channel images with `save_observation`. (#1519)
- Fixed `CaptureStdoutWrapper` mutating shared environment metadata, rejected invalid `AgentIndicator` names in `type_only` mode, and fixed observation rescaling for wide finite `float64` bounds. (#1439, #1454, #1457)
- Preserved deterministic seeding across episodes when calling `reset(seed=0)` and rejected non-positive episode counts in the MultiEpisode wrappers. (#1440, #1421)
- Updated `average_total_reward` to honor action masks. (#1462)
- Improved API and seed tests to check reset outputs, respect action masks from `info`, run the requested number of cycles, and compare action spaces across agents. Fixed test handling of AEC `step()` and removed spurious warnings for dictionary observation spaces. (#1520, #1486, #1437, #1463, #1464, #1391)

#### Documentation updates

- Clarified Go’s 17-plane observation, how rewards accumulate in AEC environments, and when `env.agents` becomes empty after termination. (#1529, #1518, #1414)
- Corrected the action-masking tutorial to declare a dictionary observation space and documented the SMAC installation blocker. (#1485, #1525)
- Added a scripted Cooperative Pong policy and demo, updated the Multiwalker demo to use a trained policy, and refreshed Pursuit’s rendering and demo. (#1455, #1456, #1446)
- Added accessible copy buttons to code blocks, improved the favicon on high-DPI displays, and made the homepage logo readable in dark mode. (#1533, #1556, #1557)
- Added automated documentation link checking and updated docs CI to use Python 3.12. (#1445, #1444)

#### Contributors

Thanks to @antonsoo, @aroraanushri, @AryanRG, @BolunDai0216, @deavgprime,
@DenisDrobyshev, @Doribelove, @emecii, @huxiaoyi-ovo, @itzzdev09,
@jyotirmaypaliwal, @laulauraluo, @mmporong, @Mohammad2460, @mottopanikeiku,
@paranoa233, @quinnarnold, @raashish1601, @rakhimovv, @sb123sb123,
@tandede, @teddytennant, @Trenza1ore, @tzh476, @vintcessun, @yunyv,
and @yurekami for their merged pull requests, and to @jkterry1 and
@virgilt for co-authoring changes.

**Full Changelog:** [https://github.com/Farama-Foundation/PettingZoo/compare/1.27.0…1.28.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.27.0...1.28.0)

### PettingZoo 1.27.0

*Released on 2026-08-13 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.27.0) - [PyPI](https://pypi.org/project/pettingzoo/1.27.0/)*

#### PettingZoo 1.27.0 release note

This release adds `RecordVideo` wrappers, a Gymnasium-style environment registry, pygame rendering for Hanabi, and `state()` support for the Pursuit environment.

This release also removes the `gin_rummy` environment, drops support for Python 3.9, and deprecates the old environment creation API.

#### Breaking changes

* `gin_rummy` was removed from PettingZoo ([https://github.com/Farama-Foundation/PettingZoo/pull/1397](https://github.com/Farama-Foundation/PettingZoo/pull/1397)).
* Support for Python 3.9 was removed ([https://github.com/Farama-Foundation/PettingZoo/pull/1375](https://github.com/Farama-Foundation/PettingZoo/pull/1375)).
* The old environment creation API was deprecated in favor of the new environment registry ([https://github.com/Farama-Foundation/PettingZoo/pull/1403](https://github.com/Farama-Foundation/PettingZoo/pull/1403)).
* Knights Archers Zombies was updated to v11 ([https://github.com/Farama-Foundation/PettingZoo/pull/1297](https://github.com/Farama-Foundation/PettingZoo/pull/1297)).

#### New features and improvements

* `RecordVideo` wrappers were added ([https://github.com/Farama-Foundation/PettingZoo/pull/1306](https://github.com/Farama-Foundation/PettingZoo/pull/1306)).
* A Gymnasium-style environment registry was added ([https://github.com/Farama-Foundation/PettingZoo/pull/1388](https://github.com/Farama-Foundation/PettingZoo/pull/1388)).
* Pygame rendering was added to Hanabi ([https://github.com/Farama-Foundation/PettingZoo/pull/1380](https://github.com/Farama-Foundation/PettingZoo/pull/1380)).
* `state()` support was added to the Pursuit environment ([https://github.com/Farama-Foundation/PettingZoo/pull/1342](https://github.com/Farama-Foundation/PettingZoo/pull/1342)).
* An evolved Knights Archers Zombies policy demo was added ([https://github.com/Farama-Foundation/PettingZoo/pull/1384](https://github.com/Farama-Foundation/PettingZoo/pull/1384)).
* Environment startup was improved by replacing `pygame.init()` with per-subsystem initialization ([https://github.com/Farama-Foundation/PettingZoo/pull/1343](https://github.com/Farama-Foundation/PettingZoo/pull/1343)).
* Drone Swarm RL (AirSim + Stable-Baselines3) was added to the third-party environments ([https://github.com/Farama-Foundation/PettingZoo/pull/1406](https://github.com/Farama-Foundation/PettingZoo/pull/1406)).

#### Bug fixes

* Environment registry IDs were normalized to use the `-v[version]` format ([https://github.com/Farama-Foundation/PettingZoo/pull/1390](https://github.com/Farama-Foundation/PettingZoo/pull/1390)).
* `parallel_api_test` was updated to accept action spaces with shapes other than `Discrete` ([https://github.com/Farama-Foundation/PettingZoo/pull/1313](https://github.com/Farama-Foundation/PettingZoo/pull/1313)).
* Issues with the Custom Environment tutorial were fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1324](https://github.com/Farama-Foundation/PettingZoo/pull/1324)).
* The Custom Environment tutorial action masks were fixed to use `np.int8` ([https://github.com/Farama-Foundation/PettingZoo/pull/1339](https://github.com/Farama-Foundation/PettingZoo/pull/1339)).
* A broken pygame initialization test for Knights Archers Zombies was fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1369](https://github.com/Farama-Foundation/PettingZoo/pull/1369)).

#### Documentation updates

* Documentation and tutorials were updated to use the new environment registry ([https://github.com/Farama-Foundation/PettingZoo/pull/1404](https://github.com/Farama-Foundation/PettingZoo/pull/1404)).
* MAgent and MPE users are now directed to MAgent2 and MPE2 on the documentation site ([https://github.com/Farama-Foundation/PettingZoo/pull/1417](https://github.com/Farama-Foundation/PettingZoo/pull/1417)).
* The Hanabi observation layout documentation was corrected ([https://github.com/Farama-Foundation/PettingZoo/pull/1368](https://github.com/Farama-Foundation/PettingZoo/pull/1368)).
* Chip information in the Texas Hold’em environment documentation was clarified ([https://github.com/Farama-Foundation/PettingZoo/pull/1316](https://github.com/Farama-Foundation/PettingZoo/pull/1316)).
* The third-party dilemmas environment documentation was updated ([https://github.com/Farama-Foundation/PettingZoo/pull/1337](https://github.com/Farama-Foundation/PettingZoo/pull/1337)).
* The Stable-Baselines3 Connect Four documentation link was fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1325](https://github.com/Farama-Foundation/PettingZoo/pull/1325)).

#### Contributors

This release includes contributions from: @b10902118, @BolunDai0216, @discobot, @dm-ackerman, @duncan-hintz, @jkterry1, @Kayzwer, @Lauqz, @mfornet, @mrochk, @Nikelroid, @nightly, @RewardGuard, @teddytennant, @Trenza1ore, @tzh476, @virgilt, @Wovchena

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.26.1…1.27.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.26.1...1.27.0)

### PettingZoo 1.26.1

*Released on 2026-04-27 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.26.1) - [PyPI](https://pypi.org/project/pettingzoo/1.26.1/)*

#### PettingZoo 1.26.1 release note

This is a patch release for PettingZoo addressing dependency updates.

#### Dependency updates

- Updated Ray dependency in tutorials from 2.7.0 to 2.55.0 ([https://github.com/Farama-Foundation/PettingZoo/pull/1329](https://github.com/Farama-Foundation/PettingZoo/pull/1329)).

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.26.0…1.26.1](https://github.com/Farama-Foundation/PettingZoo/compare/1.26.0...1.26.1)

### PettingZoo 1.26.0

*Released on 2026-04-26 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.26.0) - [PyPI](https://pypi.org/project/pettingzoo/1.26.0/)*

#### PettingZoo 1.26.0 release note

This is a maintenance release for PettingZoo, adding support for `Python 3.13` and `Python 3.14`.

This release also removes the deprecated MPE environments from PettingZoo. MPE environments are now maintained in the package [MPE2](http://mpe2.farama.org).

#### Breaking changes

- MPE environments were removed from PettingZoo.
- Waterworld was removed from PettingZoo.

#### New features and improvements

- Support for Python 3.13 and Python 3.14 was added.
- Python 3.13 and Python 3.14 were added to CI workflows.
- Dependency on the unmaintained `pygame` package was replaced with `pygame-ce`.
- Cooperative Pong updated to v6 ([https://github.com/Farama-Foundation/PettingZoo/pull/1292](https://github.com/Farama-Foundation/PettingZoo/pull/1292)).
- Type hinting added to Atari environments ([https://github.com/Farama-Foundation/PettingZoo/pull/1285](https://github.com/Farama-Foundation/PettingZoo/pull/1285)).

#### Bug fixes

- Updated Tune `local_dir` to `storage_path` ([https://github.com/Farama-Foundation/PettingZoo/pull/1311](https://github.com/Farama-Foundation/PettingZoo/pull/1311)).
- Fixed CleanRL Advanced PPO video recording by replacing RecordVideo with a custom RGB recorder ([https://github.com/Farama-Foundation/PettingZoo/pull/1317](https://github.com/Farama-Foundation/PettingZoo/pull/1317)).

#### Documentation updates

- Maintainer information updated ([https://github.com/Farama-Foundation/PettingZoo/pull/1309](https://github.com/Farama-Foundation/PettingZoo/pull/1309)).
- MPE documentation updated to reflect migration to `mpe2`.

#### Contributors

This release includes contributions from: @virgilt, @mwydmuch, @dm-ackerman, @David-GERARD

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.25.0…1.26.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.25.0...1.26.0)

### PettingZoo 1.25.0

*Released on 2025-04-22 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.25.0) - [PyPI](https://pypi.org/project/pettingzoo/1.25.0/)*

#### PettingZoo 1.25.0 release note

In this release of PettingZoo, we have introduced support for `python 3.12`, `gymnasium>=1.0.0`, and `agilerl>=2.0.0`. We have deprecated `python 3.8`, and added warnings to prepare the future transfer of the MPE environments to the package [MPE2](http://mpe2.farama.org) in a future release.

We have worked on implementing bug fixes since the last release in January 2024.

PettingZoo 1.25.0 coincides with a new release of [Supersuit](https://github.com/Farama-Foundation/SuperSuit).

#### Breaking changes

- Class `agent_selector` was renamed `AgentSelector` ([https://github.com/Farama-Foundation/PettingZoo/pull/1194](https://github.com/Farama-Foundation/PettingZoo/pull/1194)).
- Python 3.8 is no longer supported ([https://github.com/Farama-Foundation/PettingZoo/pull/1246](https://github.com/Farama-Foundation/PettingZoo/pull/1246)).
- Update gymnasium to >=1.0.0 ([https://github.com/Farama-Foundation/PettingZoo/pull/1272](https://github.com/Farama-Foundation/PettingZoo/pull/1272)).
- AgileRL tutorials updated for version 2.0.0 ([https://github.com/Farama-Foundation/PettingZoo/pull/1258](https://github.com/Farama-Foundation/PettingZoo/pull/1258)).

#### New features and improvements

- Unused ansi rendering code was removed from tictactoe ([https://github.com/Farama-Foundation/PettingZoo/pull/1171](https://github.com/Farama-Foundation/PettingZoo/pull/1171)).
- Compatibility with pytest version 8 was added ([https://github.com/Farama-Foundation/PettingZoo/pull/1177](https://github.com/Farama-Foundation/PettingZoo/pull/1177)).
- Unneeded warning  in Maze Craze was removed ([https://github.com/Farama-Foundation/PettingZoo/pull/1164](https://github.com/Farama-Foundation/PettingZoo/pull/1164)).
- Comments about necessary linux packages were added in README ([https://github.com/Farama-Foundation/PettingZoo/pull/1191](https://github.com/Farama-Foundation/PettingZoo/pull/1191)).
- Update to third_party_envs.md ([https://github.com/Farama-Foundation/PettingZoo/pull/1201](https://github.com/Farama-Foundation/PettingZoo/pull/1201)).
- Update the TicTacToe environment ([https://github.com/Farama-Foundation/PettingZoo/pull/1192](https://github.com/Farama-Foundation/PettingZoo/pull/1192)).
- Added radius rescaling to MPE simple env ([https://github.com/Farama-Foundation/PettingZoo/pull/1213](https://github.com/Farama-Foundation/PettingZoo/pull/1213)).
- Add an easy-to-install gfootball environment, SMAC and SMACv2 with pettingzoo apis in `third_party_envs` ([https://github.com/Farama-Foundation/PettingZoo/pull/1217](https://github.com/Farama-Foundation/PettingZoo/pull/1217)).
- Box Jump added to third party environments ([https://github.com/Farama-Foundation/PettingZoo/pull/1276](https://github.com/Farama-Foundation/PettingZoo/pull/1276)).
- Support for python 3.12 enabled ([https://github.com/Farama-Foundation/PettingZoo/pull/1226](https://github.com/Farama-Foundation/PettingZoo/pull/1226)).
- Duplicate code in RLCard environments removed ([https://github.com/Farama-Foundation/PettingZoo/pull/1282](https://github.com/Farama-Foundation/PettingZoo/pull/1282)).
- Deprecation warnings added to MPE imports ([https://github.com/Farama-Foundation/PettingZoo/pull/1280](https://github.com/Farama-Foundation/PettingZoo/pull/1280)).

#### Bug fixes

- 30,000-ish warnings from pytest fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1157](https://github.com/Farama-Foundation/PettingZoo/pull/1157)).
- Pyright upgrade fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1166](https://github.com/Farama-Foundation/PettingZoo/pull/1166)).
- Typo fix in parallel API link in `custom_environment.index.md` ([https://github.com/Farama-Foundation/PettingZoo/pull/1183](https://github.com/Farama-Foundation/PettingZoo/pull/1183)).
- MacOS pygame `no hardware accelerated device` error fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1190](https://github.com/Farama-Foundation/PettingZoo/pull/1190)).
- Test to handle nested observation dicts fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1172](https://github.com/Farama-Foundation/PettingZoo/pull/1172)).
- Images that weren’t rendering correctly with inline LaTeX fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1198](https://github.com/Farama-Foundation/PettingZoo/pull/1198)).
- Bug in SB3 tutorial ActionMask fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1203](https://github.com/Farama-Foundation/PettingZoo/pull/1203)).
- TerminateIllegalWrapper bug fix ([https://github.com/Farama-Foundation/PettingZoo/pull/1206](https://github.com/Farama-Foundation/PettingZoo/pull/1206)).
- Order enforcing wrapper bug fix ([https://github.com/Farama-Foundation/PettingZoo/pull/1205](https://github.com/Farama-Foundation/PettingZoo/pull/1205)).
- Fixed error in render function for CustomActionMaskedEnvironment Class ([https://github.com/Farama-Foundation/PettingZoo/pull/1239](https://github.com/Farama-Foundation/PettingZoo/pull/1239)).
- Broken tests for connect_four fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1243](https://github.com/Farama-Foundation/PettingZoo/pull/1243)).
- Github Workflow for Building Documentations fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1268](https://github.com/Farama-Foundation/PettingZoo/pull/1268)).
- Pyright type error fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1270](https://github.com/Farama-Foundation/PettingZoo/pull/1270)).
- AgileRL tutorial CI/CD workflow fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1275](https://github.com/Farama-Foundation/PettingZoo/pull/1275)).
- AECEnv/ParallelEnv rps examples made deterministic by fixing the setting of the RNG seed ([https://github.com/Farama-Foundation/PettingZoo/pull/1277](https://github.com/Farama-Foundation/PettingZoo/pull/1277)).
- Items used in the library were not explicitly exported and now are ([https://github.com/Farama-Foundation/PettingZoo/pull/1283](https://github.com/Farama-Foundation/PettingZoo/pull/1283)).
- build-publish workflow fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1293](https://github.com/Farama-Foundation/PettingZoo/pull/1293)).

#### Documentation updates

- Observation type in parallel_rps doc example was corrected ([https://github.com/Farama-Foundation/PettingZoo/pull/1170](https://github.com/Farama-Foundation/PettingZoo/pull/1170)).
- Observation space documentation in simple_adversary.py was corrected ([https://github.com/Farama-Foundation/PettingZoo/pull/1189](https://github.com/Farama-Foundation/PettingZoo/pull/1189)).
- Documentation of the observation format in Simple World Comm was updated ([https://github.com/Farama-Foundation/PettingZoo/pull/1212](https://github.com/Farama-Foundation/PettingZoo/pull/1212)).
- Dead link fixed in Tianshou tutorial ([https://github.com/Farama-Foundation/PettingZoo/pull/1214](https://github.com/Farama-Foundation/PettingZoo/pull/1214)).
- Swapped colors in waterworld description fixed ([https://github.com/Farama-Foundation/PettingZoo/pull/1210](https://github.com/Farama-Foundation/PettingZoo/pull/1210)).
- Removing an erroneous paragraph in “About AEC” ([https://github.com/Farama-Foundation/PettingZoo/pull/1247](https://github.com/Farama-Foundation/PettingZoo/pull/1247)).
- Update PistonBall documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1245](https://github.com/Farama-Foundation/PettingZoo/pull/1245)).
- Fix Documentation to properly match/display the correct environment for Pong ([https://github.com/Farama-Foundation/PettingZoo/pull/1257](https://github.com/Farama-Foundation/PettingZoo/pull/1257)).
- AgileRL tutorials documentation updated for version 2.0.0 ([https://github.com/Farama-Foundation/PettingZoo/pull/1258](https://github.com/Farama-Foundation/PettingZoo/pull/1258)).
- Deprecation warnings added to MPE documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1280](https://github.com/Farama-Foundation/PettingZoo/pull/1280)).

#### New Contributors

* @dm-ackerman made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1157](https://github.com/Farama-Foundation/PettingZoo/pull/1157)
* @mikepratt1 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1196](https://github.com/Farama-Foundation/PettingZoo/pull/1196)
* @JorasOliveira made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1201](https://github.com/Farama-Foundation/PettingZoo/pull/1201)
* @pandyah5 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1212](https://github.com/Farama-Foundation/PettingZoo/pull/1212)
* @ajmeek made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1214](https://github.com/Farama-Foundation/PettingZoo/pull/1214)
* @Zoraiyo made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1210](https://github.com/Farama-Foundation/PettingZoo/pull/1210)
* @xihuai18 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1217](https://github.com/Farama-Foundation/PettingZoo/pull/1217)
* @florin-pop made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1218](https://github.com/Farama-Foundation/PettingZoo/pull/1218)
* @mariojerez made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1239](https://github.com/Farama-Foundation/PettingZoo/pull/1239)
* @MatthewSbar made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1234](https://github.com/Farama-Foundation/PettingZoo/pull/1234)
* @Tanmay692004 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1256](https://github.com/Farama-Foundation/PettingZoo/pull/1256)
* @ema-pe made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1247](https://github.com/Farama-Foundation/PettingZoo/pull/1247)
* @yjhan96 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1263](https://github.com/Farama-Foundation/PettingZoo/pull/1263)
* @anordin95 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1245](https://github.com/Farama-Foundation/PettingZoo/pull/1245)
* @kuds made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1257](https://github.com/Farama-Foundation/PettingZoo/pull/1257)
* @zzbuzzard made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/1276](https://github.com/Farama-Foundation/PettingZoo/pull/1276)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.24.3…1.25.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.24.3...1.25.0)

### PettingZoo 1.24.3

*Released on 2024-01-18 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.3) - [PyPI](https://pypi.org/project/pettingzoo/1.24.3/)*

#### PettingZoo 1.24.3 Release Notes:

This is a minor release with some minor bugfixes, improvements, documentation updates. Most notably, we have added a `state` function to the multiwalker env, and fixed a bug causing wrappers to clear custom attributes from underlying environments, see [https://github.com/Farama-Foundation/PettingZoo/pull/1140](https://github.com/Farama-Foundation/PettingZoo/pull/1140) for more information.

We have also added a dictionary, mapping from env name to env modules for each environment type, accessible as follows: `from pettingzoo.mpe import mpe_environments`. These mapping are combined to make a list of all environments: `from pettingzoo.utils.all_modules import all_environments`, both mappings containing keys such as `mpe/simple_adversary_v3`. For more information, see [https://github.com/Farama-Foundation/PettingZoo/pull/1155](https://github.com/Farama-Foundation/PettingZoo/pull/1155)

#### New Features and Improvements

* feature/provide access to wrapped attr ([https://github.com/Farama-Foundation/PettingZoo/pull/1140](https://github.com/Farama-Foundation/PettingZoo/pull/1140))
* Adding state function to multiwalker ([https://github.com/Farama-Foundation/PettingZoo/pull/1149](https://github.com/Farama-Foundation/PettingZoo/pull/1149))
* Add mappings from env name to env module (e.g., `mpe_environments`) in addition to `all_environments` ([https://github.com/Farama-Foundation/PettingZoo/pull/1155](https://github.com/Farama-Foundation/PettingZoo/pull/1155))

#### Bug Fixes

* Fix ray requirements for tutorial ([https://github.com/Farama-Foundation/PettingZoo/pull/1139](https://github.com/Farama-Foundation/PettingZoo/pull/1139))
* Fix MPE SimpleEnv continuous actions to move in the same direction as discrete case ([https://github.com/Farama-Foundation/PettingZoo/pull/1144](https://github.com/Farama-Foundation/PettingZoo/pull/1144))

#### Documentation Updates

* Add MATS Gym to 3rd party env list ([https://github.com/Farama-Foundation/PettingZoo/pull/1152](https://github.com/Farama-Foundation/PettingZoo/pull/1152))
* Fix the comments for check_for_winner ([https://github.com/Farama-Foundation/PettingZoo/pull/1148](https://github.com/Farama-Foundation/PettingZoo/pull/1148))
* Include AgileRL tutorials in tutorials list in README.md ([https://github.com/Farama-Foundation/PettingZoo/pull/1137](https://github.com/Farama-Foundation/PettingZoo/pull/1137))
* Added single quotes around pip install arguments with square brackets ([https://github.com/Farama-Foundation/PettingZoo/pull/1153](https://github.com/Farama-Foundation/PettingZoo/pull/1153))
* Add single quotes around all pip install extras ([https://github.com/Farama-Foundation/PettingZoo/pull/1154](https://github.com/Farama-Foundation/PettingZoo/pull/1154))

#### Contributors

This release includes contributions from: @elliottower, @ffelten, @axelbr, @shahofblah, @helpingstar and @nicku-a

Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at [https://discord.gg/nhvKkYa6qX](https://discord.gg/nhvKkYa6qX)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.24.2…1.24.3](https://github.com/Farama-Foundation/PettingZoo/compare/1.24.2...1.24.3)

### PettingZoo 1.24.2

*Released on 2023-11-16 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.2) - [PyPI](https://pypi.org/project/pettingzoo/1.24.2/)*

#### PettingZoo 1.24.2 Release Notes:

This release includes three new tutorials from [AgileRL](https://github.com/AgileRL/AgileRL), as well as a number of bugfixes, testing improvements, and documentation updates.

#### New Features and Improvements

* AgileRL tutorials: [MATD3](https://pettingzoo.farama.org/main/tutorials/agilerl/MATD3/), [MADDPG](https://pettingzoo.farama.org/main/tutorials/agilerl/MADDPG/), and [DQN](https://pettingzoo.farama.org/main/tutorials/agilerl/DQN/) self-play/curriculum learning ([https://github.com/Farama-Foundation/PettingZoo/pull/1086](https://github.com/Farama-Foundation/PettingZoo/pull/1086), [https://github.com/Farama-Foundation/PettingZoo/pull/1124](https://github.com/Farama-Foundation/PettingZoo/pull/1124), [https://github.com/Farama-Foundation/PettingZoo/pull/1128](https://github.com/Farama-Foundation/PettingZoo/pull/1128))
  * These are now our most highly performant and actively maintained tutorials, visit the [AgileRL discord](https://discord.gg/eB8HyTA2ux) questions/troubleshooting
* Add multi-episode wrapper for AEC and parallel envs ([https://github.com/Farama-Foundation/PettingZoo/pull/1105](https://github.com/Farama-Foundation/PettingZoo/pull/1105))
  * This can be used for example, for evaluating the results of multiple rounds of Texas Hold’em Poker, rather than a single hand

#### Bug Fixes

* Check `parallel_seed_test` for all envs, fix `seed_test` to actually use `num_cycles` arg ([https://github.com/Farama-Foundation/PettingZoo/pull/1088](https://github.com/Farama-Foundation/PettingZoo/pull/1088))
* Fix hanabi not rendering on `env.step()`, clean up code ([https://github.com/Farama-Foundation/PettingZoo/pull/1087](https://github.com/Farama-Foundation/PettingZoo/pull/1087))
* Clean up parallel_api_test ([https://github.com/Farama-Foundation/PettingZoo/pull/1095](https://github.com/Farama-Foundation/PettingZoo/pull/1095))
* Update CONTRIBUTING.md to include testing requirements ([https://github.com/Farama-Foundation/PettingZoo/pull/1097](https://github.com/Farama-Foundation/PettingZoo/pull/1097))
* Update parallel_test.py to support Ray RLLib MultiAgentEnv ([https://github.com/Farama-Foundation/PettingZoo/pull/1096](https://github.com/Farama-Foundation/PettingZoo/pull/1096))
* Bugfixes for RLCard environments: render fps, black screen flashing ([https://github.com/Farama-Foundation/PettingZoo/pull/1103](https://github.com/Farama-Foundation/PettingZoo/pull/1103))
* Allow parallel envs to have other optional keys in info/obs dicts (e.g., “common”) ([https://github.com/Farama-Foundation/PettingZoo/pull/1110](https://github.com/Farama-Foundation/PettingZoo/pull/1110))
* Dead variable removal + macOS pygame fix ([https://github.com/Farama-Foundation/PettingZoo/pull/1107](https://github.com/Farama-Foundation/PettingZoo/pull/1107))
* Update Ray tutorials to RLlib 2.7.0 by ([https://github.com/Farama-Foundation/PettingZoo/pull/1112](https://github.com/Farama-Foundation/PettingZoo/pull/1112))
* Change AEC `last()` to assert `agent is not None`, accounting for non-string `AgentID`’s ([https://github.com/Farama-Foundation/PettingZoo/pull/1120](https://github.com/Farama-Foundation/PettingZoo/pull/1120))
* Fix typo simple_reference docstring, fix workflows to use python 3.11 by default ([https://github.com/Farama-Foundation/PettingZoo/pull/1128](https://github.com/Farama-Foundation/PettingZoo/pull/1128))
* Fix minor bug in TerminateIllegal wrapper indexing empty info dict ([https://github.com/Farama-Foundation/PettingZoo/pull/1129](https://github.com/Farama-Foundation/PettingZoo/pull/1129))
* Fix a rendering bug of MPE environment by ([https://github.com/Farama-Foundation/PettingZoo/pull/1130](https://github.com/Farama-Foundation/PettingZoo/pull/1130))
* Fix agent indexing bug in SB3 tutorials ([https://github.com/Farama-Foundation/PettingZoo/pull/1133](https://github.com/Farama-Foundation/PettingZoo/pull/1133))
* Fix seed test to work with action_mask in info, add tests to ensure info action masking works ([https://github.com/Farama-Foundation/PettingZoo/pull/1134](https://github.com/Farama-Foundation/PettingZoo/pull/1134))
* Fix bug with generated_agents custom AgentID tests ([https://github.com/Farama-Foundation/PettingZoo/pull/1135](https://github.com/Farama-Foundation/PettingZoo/pull/1135))

#### Documentation Updates

* Update documentation testing ([https://github.com/Farama-Foundation/PettingZoo/pull/1089](https://github.com/Farama-Foundation/PettingZoo/pull/1089), [https://github.com/Farama-Foundation/PettingZoo/pull/1090](https://github.com/Farama-Foundation/PettingZoo/pull/1090))
* Fix broken documentation links ([https://github.com/Farama-Foundation/PettingZoo/pull/1092](https://github.com/Farama-Foundation/PettingZoo/pull/1092))
* Fix typo in environment creation docs ([https://github.com/Farama-Foundation/PettingZoo/pull/1116](https://github.com/Farama-Foundation/PettingZoo/pull/1116))

#### Contributors

This release includes contributions from: @elliottower, @nicku-a, @mikepratt1, @xixinzhang, @umutucak, @jjshoots, @chrisyeh96, @Fernadoo, and @Kchour

Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at [https://discord.gg/nhvKkYa6qX](https://discord.gg/nhvKkYa6qX)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.24.1…1.24.2](https://github.com/Farama-Foundation/PettingZoo/compare/1.24.1...1.24.2)

### PettingZoo 1.24.1

*Released on 2023-09-04 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.1) - [PyPI](https://pypi.org/project/pettingzoo/1.24.1/)*

#### PettingZoo 1.24.1 Release Notes:

This is a hotfix release to fix compatibility issues with [Shimmy](https://github.com/Farama-Foundation/Shimmy), due to an unintentional typevar deletion.

Other changes include: minor fixes to the `knights_archers_zombies` environment, improved CI testing (including using [pytest-xdist](https://github.com/pytest-dev/pytest-xdist) to utilize parallelization), and new documentation testing using [pytest-markdown-docs](https://github.com/modal-labs/pytest-markdown-docs), ensuring that every codeblock in our documentation runs successfully–including environment usage scripts.

Environment creation documentation has also improved and made more beginner-friendly. The `Environment Creation Tutorial` has also been renamed to `Custom Environment Tutorial`, to avoid confusion with the Getting Started section’s `Environment Creation` page.

#### Bug Fixes

* Add back ObsDict and ActionDict to env.py ([https://github.com/Farama-Foundation/PettingZoo/pull/1077](https://github.com/Farama-Foundation/PettingZoo/pull/1077))
  * These definitions were mistakenly removed in the previous release, apologies for the inconveniences
* Fix rendering FPS and manual control script for knights_archers_zombies ([https://github.com/Farama-Foundation/PettingZoo/pull/1080](https://github.com/Farama-Foundation/PettingZoo/pull/1080))
* Clean up duplicated python tests, add additional parameter combination tests ([https://github.com/Farama-Foundation/PettingZoo/pull/1074](https://github.com/Farama-Foundation/PettingZoo/pull/1074))

#### Documentation Updates

* Add doctesting for all codeblocks in documentation, including usage scripts ([https://github.com/Farama-Foundation/PettingZoo/pull/1083](https://github.com/Farama-Foundation/PettingZoo/pull/1083))
* Update environment creation tutorials ([https://github.com/Farama-Foundation/PettingZoo/pull/1082](https://github.com/Farama-Foundation/PettingZoo/pull/1082), [https://github.com/Farama-Foundation/PettingZoo/pull/1084](https://github.com/Farama-Foundation/PettingZoo/pull/1084))

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.24.0…1.24.1](https://github.com/Farama-Foundation/PettingZoo/compare/1.24.0...1.24.1)

### PettingZoo 1.24.0

*Released on 2023-08-22 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.24.0) - [PyPI](https://pypi.org/project/pettingzoo/1.24.0/)*

#### PettingZoo 1.24.0 Release Notes:

This release includes support for Python 3.11, many updates to [Classic](https://pettingzoo.farama.org/environments/classic/) environments (including updated Chess and Hanabi environment versions, and rendering for all RLCard envs), and many bugfixes, testing expansion, documentation updates.

We are also excited to announce 3 tutorials for [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3), updated RLlib tutorials ([https://github.com/Farama-Foundation/PettingZoo/pull/1051](https://github.com/Farama-Foundation/PettingZoo/pull/1051)), and an updated [CleanRL](https://github.com/vwxyzjn/cleanrl) multi-agent Atari tutorial including [WandB](https://wandb.ai/) and [TensorBoard](https://www.tensorflow.org/tensorboard) integration.

Co-released in order to make this release possible are [SuperSuit 3.9.0](https://github.com/Farama-Foundation/SuperSuit/releases/tag/3.9.0) and [Shimmy 1.2.0](https://github.com/Farama-Foundation/Shimmy/releases/tag/v1.2.0), fixing [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3) and [OpenSpiel](https://github.com/deepmind/open_spiel) compatibility, respectively.

#### Breaking Changes

* Python 3.7 is no longer supported, as it has reached end-of-life ([link](https://endoflife.date/python))
* We have deprecated `chess_v5` in favor of updated `chess_v6`
* We have deprecated `hanabi_v4` in favor of `hanabi_v5`

#### New Features and Improvements

* Python 3.11 support ([https://github.com/Farama-Foundation/PettingZoo/pull/1029](https://github.com/Farama-Foundation/PettingZoo/pull/1029))
* Permit AgentIDs other than `str` ([https://github.com/Farama-Foundation/PettingZoo/pull/1071](https://github.com/Farama-Foundation/PettingZoo/pull/1071))
  * It is now acceptable to use other types such as integers as AgentIDs
* Add [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3) tutorial ([https://github.com/Farama-Foundation/PettingZoo/pull/1015](https://github.com/Farama-Foundation/PettingZoo/pull/1015), [https://github.com/Farama-Foundation/PettingZoo/pull/1017](https://github.com/Farama-Foundation/PettingZoo/pull/1017)), with examples for:
  * Vectorized environments with visual observations ([Knights, Archers, Zombies](https://pettingzoo.farama.org/tutorials/sb3/kaz/))
  * Vectorized environments with non-visual observations ([Waterworld](https://pettingzoo.farama.org/tutorials/sb3/waterworld/))
  * Environments with illegal action masking observations ([Connect Four](https://pettingzoo.farama.org/main/tutorials/sb3/connect_four/))
* Add updated [CleanRL](https://github.com/vwxyzjn/cleanrl) multi-agent [Atari](https://pettingzoo.farama.org/environments/atari/) example ([https://github.com/Farama-Foundation/PettingZoo/pull/1033](https://github.com/Farama-Foundation/PettingZoo/pull/1033))
  * Adapted to work with Gymnasium and current PettingZoo/SuperSuit
  * Full training script with CLI/logging and integration with [WandB](https://wandb.ai/) and [TensorBoard](https://www.tensorflow.org/tensorboard)
* Update [Chess](https://pettingzoo.farama.org/environments/classic/chess/) to v6:
  * Add checks for insufficient material, 50-moves and 3-fold repetition ([https://github.com/Farama-Foundation/PettingZoo/pull/997](https://github.com/Farama-Foundation/PettingZoo/pull/997))
  * Fix to white perspective, fix observation bug, add documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1004](https://github.com/Farama-Foundation/PettingZoo/pull/1004))
  * En passant represenation (see [docstring](https://github.com/Farama-Foundation/PettingZoo/blob/6a0498956fbd0de6b942e520ac1130e7ed6ef855/pettingzoo/classic/chess/chess_utils.py#L311)) has been made consistent with Leela Chess Zero ([https://github.com/Farama-Foundation/PettingZoo/pull/1004](https://github.com/Farama-Foundation/PettingZoo/pull/1004))
  * Update python-chess version from 1.7.0 to 1.9.4 ([https://github.com/Farama-Foundation/PettingZoo/pull/1026](https://github.com/Farama-Foundation/PettingZoo/pull/1026))
* Update [Hanabi](https://pettingzoo.farama.org/environments/classic/hanabi/) to v5:
  * Now depends on [Shimmy](https://shimmy.farama.org/)’s [OpenSpielCompatibility](https://shimmy.farama.org/environments/open_spiel/) wrapper ([https://github.com/Farama-Foundation/PettingZoo/pull/948](https://github.com/Farama-Foundation/PettingZoo/pull/948))
  * OpenSpiel is better tested, superior performance due to C++ implementation, and removes dependency on unmaintained [Hanabi Learning Environment](https://github.com/deepmind/hanabi-learning-environment)
  * First update in over 2 years, fixed a large number of issues and brought up to current code standards
* Add rendering for [Gin Rummy](https://pettingzoo.farama.org/environments/classic/gin_rummy/), [Leduc Holdem](https://pettingzoo.farama.org/environments/classic/leduc_holdem/), and [Tic-Tac-Toe](https://pettingzoo.farama.org/environments/classic/tictactoe/) ([https://github.com/Farama-Foundation/PettingZoo/pull/1054](https://github.com/Farama-Foundation/PettingZoo/pull/1054))
* Adapt [AssertOutOfBounds](https://pettingzoo.farama.org/api/wrappers/pz_wrappers/#pettingzoo.utils.wrappers.AssertOutOfBoundsWrapper) wrapper to work with all environments, rather than discrete only ([https://github.com/Farama-Foundation/PettingZoo/pull/1046](https://github.com/Farama-Foundation/PettingZoo/pull/1046))
* Add additional pre-commit hooks, doctests to match Gymnasium ([https://github.com/Farama-Foundation/PettingZoo/pull/1012](https://github.com/Farama-Foundation/PettingZoo/pull/1012))

#### Bug Fixes

* Fix [Pistonball](https://pettingzoo.farama.org/environments/butterfly/pistonball) to only render if render_mode is not None ([https://github.com/Farama-Foundation/PettingZoo/pull/1014](https://github.com/Farama-Foundation/PettingZoo/pull/1014))
* Fix [Connect Four](https://pettingzoo.farama.org/environments/classic/connect_four/) not switching to next agent after termination ([https://github.com/Farama-Foundation/PettingZoo/pull/1020](https://github.com/Farama-Foundation/PettingZoo/pull/1020))
* Fix classic environments screen sizes, add type hints, fix pre-commit ([https://github.com/Farama-Foundation/PettingZoo/pull/998](https://github.com/Farama-Foundation/PettingZoo/pull/998))
* Fix all environments to render at correct FPS, clean up pygame code ([https://github.com/Farama-Foundation/PettingZoo/pull/999](https://github.com/Farama-Foundation/PettingZoo/pull/999))
* Fix SuperSuit integration for [SB3 tutorials](https://pettingzoo.farama.org/tutorials/sb3/) ([https://github.com/Farama-Foundation/PettingZoo/pull/1031](https://github.com/Farama-Foundation/PettingZoo/pull/1031))
* Update [CleanRL tutorial](https://pettingzoo.farama.org/tutorials/cleanrl/) requirements to most recent SuperSuit/PettingZoo versions ([https://github.com/Farama-Foundation/PettingZoo/pull/1019](https://github.com/Farama-Foundation/PettingZoo/pull/1019))
* Update [RLlib tutorial](https://pettingzoo.farama.org/tutorials/rllib/) requirements to most recent SuperSuit/PettingZoo versions by ([https://github.com/Farama-Foundation/PettingZoo/pull/1018](https://github.com/Farama-Foundation/PettingZoo/pull/1018))
* Fix typo in Waterworld documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1058](https://github.com/Farama-Foundation/PettingZoo/pull/1058))

#### Documentation Updates

* Add working usage examples for every environment automatically ([https://github.com/Farama-Foundation/PettingZoo/pull/1057](https://github.com/Farama-Foundation/PettingZoo/pull/1057))
* Significantly expand [AEC](https://pettingzoo.farama.org/api/aec/) and [Parallel API](https://pettingzoo.farama.org/api/parallel/#) documentation with comparisons to EFGs/POSGs ([https://github.com/Farama-Foundation/PettingZoo/pull/1041](https://github.com/Farama-Foundation/PettingZoo/pull/1041), [https://github.com/Farama-Foundation/PettingZoo/pull/1055](https://github.com/Farama-Foundation/PettingZoo/pull/1055))
* Enable doctesting to ensure docstring code examples are correct ([https://github.com/Farama-Foundation/PettingZoo/pull/1016](https://github.com/Farama-Foundation/PettingZoo/pull/1016))
* Update environments demo and environment GIFs ([https://github.com/Farama-Foundation/PettingZoo/pull/993](https://github.com/Farama-Foundation/PettingZoo/pull/993), [https://github.com/Farama-Foundation/PettingZoo/pull/1011](https://github.com/Farama-Foundation/PettingZoo/pull/1011))
* Fix typos in [Tianshou tutorial](https://pettingzoo.farama.org/tutorials/tianshou/) ([https://github.com/Farama-Foundation/PettingZoo/pull/994](https://github.com/Farama-Foundation/PettingZoo/pull/994))
* Update and expand [Chess](https://pettingzoo.farama.org/environments/classic/chess/) documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1002](https://github.com/Farama-Foundation/PettingZoo/pull/1002), [https://github.com/Farama-Foundation/PettingZoo/pull/1003](https://github.com/Farama-Foundation/PettingZoo/pull/1003), [https://github.com/Farama-Foundation/PettingZoo/pull/1013](https://github.com/Farama-Foundation/PettingZoo/pull/1013))
* Update documentation site [Chess](https://pettingzoo.farama.org/environments/classic/chess/) gif to use current version and pixel art instead of ascii ([https://github.com/Farama-Foundation/PettingZoo/pull/1010](https://github.com/Farama-Foundation/PettingZoo/pull/1010))
* Add pre-commit, code style black badges to README ([https://github.com/Farama-Foundation/PettingZoo/pull/1024](https://github.com/Farama-Foundation/PettingZoo/pull/1024))
* Add third party environment: [Interactive Connect Four](https://pettingzoo.farama.org/main/environments/third_party_envs/#interactive-connect-four) using HuggingFace Spaces ([https://github.com/Farama-Foundation/PettingZoo/pull/1034](https://github.com/Farama-Foundation/PettingZoo/pull/1034))
* Fix typos in parallel env documentation ([https://github.com/Farama-Foundation/PettingZoo/pull/1047](https://github.com/Farama-Foundation/PettingZoo/pull/1047), [https://github.com/Farama-Foundation/PettingZoo/pull/1045](https://github.com/Farama-Foundation/PettingZoo/pull/1045))
* Fix typos in environment creation tutorial ([https://github.com/Farama-Foundation/PettingZoo/pull/1036](https://github.com/Farama-Foundation/PettingZoo/pull/1036), [https://github.com/Farama-Foundation/PettingZoo/pull/1037](https://github.com/Farama-Foundation/PettingZoo/pull/1037), [https://github.com/Farama-Foundation/PettingZoo/pull/1038](https://github.com/Farama-Foundation/PettingZoo/pull/1038))

#### Contributors

This release includes contributions from: @elliottower, @DmytroIvasiuk, @jacob975, @dylwil3, @Jammf, @Bamboofungus, @BertrandDecoster, @murtazarang and @pimpale.

Many thanks to our contributors, as well as many past contributors who have made this possible. We would also like to thank everyone who has helped out with bug reports or feature suggestions, which are critical to our development. We are always welcoming new contributors, if you are interested please join our Discord server at [https://discord.gg/nhvKkYa6qX](https://discord.gg/nhvKkYa6qX)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.23.1…1.24.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.23.1...1.24.0)

### PettingZoo 1.23.1

*Released on 2023-05-24 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.23.1) - [PyPI](https://pypi.org/project/pettingzoo/1.23.1/)*

#### **PettingZoo 1.23.1 Release Notes:**

This release is a small hotfix to fix compatibility issues with [Shimmy](https://github.com/Farama-Foundation/shimmy) and other small bugs.

##### **Bug Fixes:**

* Fix bug in API test `test_action_flexibility()` ([https://github.com/Farama-Foundation/PettingZoo/pull/986](https://github.com/Farama-Foundation/PettingZoo/pull/986))
  * Fixes tests for Shimmy’s OpenSpiel wrapper
* Remove `ParrellEnv.seed()` ([https://github.com/Farama-Foundation/PettingZoo/pull/987](https://github.com/Farama-Foundation/PettingZoo/pull/987))
* Update RLlib requirements ([https://github.com/Farama-Foundation/PettingZoo/pull/992](https://github.com/Farama-Foundation/PettingZoo/pull/992))
  * Note: RLlib’s PettingZoo wrapper is currently broken, but will be fixed with [https://github.com/ray-project/ray/pull/34696](https://github.com/ray-project/ray/pull/34696) and [https://github.com/ray-project/ray/pull/32999](https://github.com/ray-project/ray/pull/32999)

##### **Documentation Updates:**

* Add info about aec and parallel APIs to homepage ([https://github.com/Farama-Foundation/PettingZoo/pull/985](https://github.com/Farama-Foundation/PettingZoo/pull/985))
* Create CITATION.cff ([https://github.com/Farama-Foundation/PettingZoo/pull/990](https://github.com/Farama-Foundation/PettingZoo/pull/990))
* Added Carla gym to third_party_envs.md ([https://github.com/Farama-Foundation/PettingZoo/pull/991](https://github.com/Farama-Foundation/PettingZoo/pull/991))

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.23.0…1.23.1](https://github.com/Farama-Foundation/PettingZoo/compare/1.23.0...1.23.1)

### PettingZoo 1.23.0

*Released on 2023-05-15 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.23.0) - [PyPI](https://pypi.org/project/pettingzoo/1.23.0/)*

#### **PettingZoo 1.23.0 Release Notes:**

This release finishes the process of standardizing the PettingZoo API to fully match [Gymnasium](https://github.com/Farama-Foundation/Gymnasium). The deprecated `env.seed()` method has been removed in favor of `env.reset(seed=seed)`, and the `return_info` argument from `reset()` has been removed—info is now always returned on reset.

New features include full support for serialization using [Pickle](https://docs.python.org/3/library/pickle.html), and updated testing: [pickle tests](https://github.com/Farama-Foundation/PettingZoo/pull/928), [improved API test](https://github.com/Farama-Foundation/PettingZoo/pull/946), and [re-written seed test](https://github.com/Farama-Foundation/PettingZoo/pull/946) (matching Gymnasium). The library has also been updated to use `pyproject.toml`, to make installation more consistent and reliable, and to comply with [PEP 621](https://peps.python.org/pep-0621/) standards.

This release includes significant documentation updates: full installation and usage examples for each environment type ([Atari](https://pettingzoo.farama.org/environments/atari/#installation), [Butterfly](https://pettingzoo.farama.org/environments/butterfly/#installation), [Classic](https://pettingzoo.farama.org/environments/classic/#installation), [MPE](https://pettingzoo.farama.org/environments/mpe/#installation), [SISL](https://pettingzoo.farama.org/environments/sisl/#installation)), 9+ new [third-party-environments](https://pettingzoo.farama.org/environments/third_party_envs/), new [action masking documentation](https://pettingzoo.farama.org/api/aec/#action-masking), new [LangChain tutorial](https://pettingzoo.farama.org/tutorials/langchain/), updated [CleanRL](https://pettingzoo.farama.org/tutorials/cleanrl/), [Tianshou](https://pettingzoo.farama.org/tutorials/tianshou/), and [RLlib](https://pettingzoo.farama.org/tutorials/rllib/) tutorials, and more.

##### **Breaking Changes:**

To ensure full consistency between the PettingZoo and Gymnasium API’s, the following changes have been made:

The deprecated environment `seed()` method has been fully removed.

* To seed an environment, call `env.reset(seed=0)`

The  `return_info` argument has been removed from the `reset()` function.

* Calls to`reset()` will now always return `observation` and `info`.

##### **New Features and Improvements**

* Action masking is now supported using either `observation[action_mask]` or `info[action_mask]`, with documentation and examples (#953)
* Replace setup.py with pyproject.toml (#875)
* Remove `return_info` argument from `reset()` (#890)
* Add type hinting for utils and base environments (#964)
* Add `aec_wrapper_fn` to match `parallel_wrapper_fn` (#879)
* Update SISL [Waterworld](https://pettingzoo.farama.org/environments/sisl/waterworld/) environment to increase maximum acceleration, for smoother behavior (#882)
* Update MPE simple_spread agent reward (#894), update all MPE envs to update position before velocity, matching the original paper (#970)

##### **Bug Fixes:**

* Rename `BaseParallelWraper` to `BaseParallelWrapper` (fixed typo) (#876, #908)
* Removed casting actions to int in parallel_to_aec conversion (#975)
* Fix broken Tianshou tutorial and update dependencies (#980)
* Fix an issue where MPE envs would render black screen when using the `rgb_array` mode (#874)
* Fix failing CI tests in GitHub workflows (#886)
* Fix minor linting issues with pre-commit hooks (#835)
* Resolve a large number of pytest warnings (#897)
* Remove unnecessary lines in MPE code (#891)
* Update Tianshou and CleanRL tutorials to work with the new API changes (#984)

##### **Documentation Updates:**

* Add full installation and usage examples for each environment type (#906)
* Update [Third-Party Environments](https://pettingzoo.farama.org/environments/third_party_envs/) with two new custom board game environments ([gobblet-rl](https://github.com/elliottower/gobblet-rl) and [cathedral-rl](https://github.com/elliottower/cathedral-rl)) (#907)
* Add full documentation for wrappers (including Shimmy compatibility wrappers) (#904, #942)
* Add LangChain tutorial (#979)
* Updated EnvironmentCreation tutorial (#903, #972)
* Updated Tianshou Tutorial (#980)
* Update README with getting started information (#950)
* Add installation instructions to Getting Started documentation page (#968)
* Update docs contributing [README](https://github.com/Farama-Foundation/PettingZoo/blob/master/docs/README.md) (#883)
* Update homepage to include video demonstrating environments, cleanup homepage text, add logo (#954, #960)

**Full Changelog**: [1.22.3…1.23.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.22.3...1.23.0)

### 1.22.4

*Released on 2023-03-20 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.4) - [PyPI](https://pypi.org/project/pettingzoo/1.22.4/)*

#### This release has been yanked due to breaking API changes. We are working hard to address this in the next release.

#### What’s Changed

##### Bug Fixes:

* Fix CI issues by [@pseudo-rnd-thoughts](https://github.com/pseudo-rnd-thoughts) in [#886](https://github.com/Farama-Foundation/PettingZoo/pull/886)
* Fix pre-commit hooks [@jjshoots](https://github.com/jjshoots) in [#835](https://github.com/Farama-Foundation/PettingZoo/pull/835)
* Fixing warnings by [@reginald-mclean](https://github.com/reginald-mclean) in [#897](https://github.com/Farama-Foundation/PettingZoo/pull/897)
* Fix typo: BaseParallelWraper renamed to BaseParallelWrapper by [@mikcnt](https://github.com/mikcnt) in [#876](https://github.com/Farama-Foundation/PettingZoo/pull/876) and [@jjshoots](https://github.com/jjshoots) in [#908](https://github.com/Farama-Foundation/PettingZoo/pull/908)
* Fixed: black screen rendering for MPE env in rgb_array mode by [@cibeah](https://github.com/cibeah) in [#874](https://github.com/Farama-Foundation/PettingZoo/pull/874)
* Remove unnecessary lines  in MPE by [@sushant1212](https://github.com/sushant1212) in [#891](https://github.com/Farama-Foundation/PettingZoo/pull/891)
* New Features and Improvements
* Replace setup.py with pyproject.toml by [@jjshoots](https://github.com/jjshoots) in [#875](https://github.com/Farama-Foundation/PettingZoo/pull/875)
* Remove `return_info` argument from `reset()` by [@jjshoots](https://github.com/jjshoots) in [#890](https://github.com/Farama-Foundation/PettingZoo/pull/890)
* Breaking change: calling `reset(return_info=True)` will now throw an error
* Done to match Gymnasium ([link](https://github.com/Farama-Foundation/Gymnasium/commit/3a8daafce113c6161190c0252c6a3a340cc38fd4))
* add aec_wrapper_fn by [@Kallinteris-Andreas](https://github.com/Kallinteris-Andreas) in [#879](https://github.com/Farama-Foundation/PettingZoo/pull/879)
* Waterworld increase maximum acceleration by [@jjshoots](https://github.com/jjshoots) in [#882](https://github.com/Farama-Foundation/PettingZoo/pull/882)
* Update MPE simple_spread agent reward by [@sushant1212](https://github.com/sushant1212) in [#894](https://github.com/Farama-Foundation/PettingZoo/pull/894)

##### Documentation Updates:

* Add a new CONTRIBUTING.md for documentation by [@mgoulao](https://github.com/mgoulao) in [#883](https://github.com/Farama-Foundation/PettingZoo/pull/883)
* Add usage examples for each environment type by [@elliottower](https://github.com/elliottower) in [#906](https://github.com/Farama-Foundation/PettingZoo/pull/906)
* Update third_party_envs.md by [@elliottower](https://github.com/elliottower) in [#907](https://github.com/Farama-Foundation/PettingZoo/pull/907)
* Add updated favicon to documentation website by [@mgoulao](https://github.com/mgoulao) in [#880](https://github.com/Farama-Foundation/PettingZoo/pull/880)
* Fix typo in EnvironmentCreation tutorial by [@elliottower](https://github.com/elliottower) in [#903](https://github.com/Farama-Foundation/PettingZoo/pull/903)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.22.3…1.22.4](https://github.com/Farama-Foundation/PettingZoo/compare/1.22.3...1.22.4)

### 1.22.3

*Released on 2022-12-28 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.3) - [PyPI](https://pypi.org/project/pettingzoo/1.22.3/)*

#### What’s Changed

* Waterworld_v4: Fixed incorrect pursuer being selected when adding rewards by @TheMikeste1 in [https://github.com/Farama-Foundation/PettingZoo/pull/855](https://github.com/Farama-Foundation/PettingZoo/pull/855)
* Remove AEC diagrams from environments pages by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/856](https://github.com/Farama-Foundation/PettingZoo/pull/856)
* Add information about MAgent2 standalone package by @dsctt in [https://github.com/Farama-Foundation/PettingZoo/pull/857](https://github.com/Farama-Foundation/PettingZoo/pull/857)
* Switch flake8 from gitlab to github by @RedTachyon in [https://github.com/Farama-Foundation/PettingZoo/pull/858](https://github.com/Farama-Foundation/PettingZoo/pull/858)
* workflow fix by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/867](https://github.com/Farama-Foundation/PettingZoo/pull/867)
* Versioning by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/865](https://github.com/Farama-Foundation/PettingZoo/pull/865)
* Bump pillow from 9.2.0 to 9.3.0 in /tutorials/Ray by @dependabot in [https://github.com/Farama-Foundation/PettingZoo/pull/859](https://github.com/Farama-Foundation/PettingZoo/pull/859)
* [https://github.com/Farama-Foundation/PettingZoo/security/dependabot/3](https://github.com/Farama-Foundation/PettingZoo/security/dependabot/3) by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/869](https://github.com/Farama-Foundation/PettingZoo/pull/869)
* wrappers documentation: get `to_parallel` from utils.conversions by @AndrewRWilliams in [https://github.com/Farama-Foundation/PettingZoo/pull/870](https://github.com/Farama-Foundation/PettingZoo/pull/870)
* support Python 3.11 by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/872](https://github.com/Farama-Foundation/PettingZoo/pull/872)

#### New Contributors

* @TheMikeste1 made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/855](https://github.com/Farama-Foundation/PettingZoo/pull/855)
* @dependabot made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/859](https://github.com/Farama-Foundation/PettingZoo/pull/859)
* @AndrewRWilliams made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/870](https://github.com/Farama-Foundation/PettingZoo/pull/870)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.22.2…1.22.3](https://github.com/Farama-Foundation/PettingZoo/compare/1.22.2...1.22.3)

### 1.22.2

*Released on 2022-11-11 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.2) - [PyPI](https://pypi.org/project/pettingzoo/1.22.2/)*

#### What’s Changed

* Fixing for Issue #840 by @BolunDai0216 in [https://github.com/Farama-Foundation/PettingZoo/pull/841](https://github.com/Farama-Foundation/PettingZoo/pull/841)
* fix #845 by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/846](https://github.com/Farama-Foundation/PettingZoo/pull/846)
* added GitHub Issue Forms as proposed in #844 by @tobirohrer in [https://github.com/Farama-Foundation/PettingZoo/pull/848](https://github.com/Farama-Foundation/PettingZoo/pull/848)
* Changed reward logic in Waterworld by @BolunDai0216 in [https://github.com/Farama-Foundation/PettingZoo/pull/843](https://github.com/Farama-Foundation/PettingZoo/pull/843)
* ENH: add gui to chess by @younik in [https://github.com/Farama-Foundation/PettingZoo/pull/842](https://github.com/Farama-Foundation/PettingZoo/pull/842)
* change paradigm of parallel api loops by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/847](https://github.com/Farama-Foundation/PettingZoo/pull/847)
* Remove magent docs artifacts by @dsctt in [https://github.com/Farama-Foundation/PettingZoo/pull/850](https://github.com/Farama-Foundation/PettingZoo/pull/850)
* tianshou tuts fixed by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/852](https://github.com/Farama-Foundation/PettingZoo/pull/852)
* Overhaul env creation guide by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/838](https://github.com/Farama-Foundation/PettingZoo/pull/838)
* Fix: set render_mode in tianshou tutorials (#853) by @RaffaeleGalliera in [https://github.com/Farama-Foundation/PettingZoo/pull/854](https://github.com/Farama-Foundation/PettingZoo/pull/854)

#### New Contributors

* @tobirohrer made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/848](https://github.com/Farama-Foundation/PettingZoo/pull/848)
* @RaffaeleGalliera made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/854](https://github.com/Farama-Foundation/PettingZoo/pull/854)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.22.1…1.22.2](https://github.com/Farama-Foundation/PettingZoo/compare/1.22.1...1.22.2)

### 1.22.1

*Released on 2022-10-25 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.1) - [PyPI](https://pypi.org/project/pettingzoo/1.22.1/)*

#### What’s Changed

* Docs Update 2 by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/817](https://github.com/Farama-Foundation/PettingZoo/pull/817)
* Remove average total reward from environments pages by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/821](https://github.com/Farama-Foundation/PettingZoo/pull/821)
* Rename core to AEC by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/822](https://github.com/Farama-Foundation/PettingZoo/pull/822)
* Add Google Analytics tag by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/825](https://github.com/Farama-Foundation/PettingZoo/pull/825)
* Remove MAgent content by @dsctt in [https://github.com/Farama-Foundation/PettingZoo/pull/823](https://github.com/Farama-Foundation/PettingZoo/pull/823)
* This updates the setup and other things by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/829](https://github.com/Farama-Foundation/PettingZoo/pull/829)
* Wd/tutorials ci by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/831](https://github.com/Farama-Foundation/PettingZoo/pull/831)
* update logo, favicon, and fix broken links by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/832](https://github.com/Farama-Foundation/PettingZoo/pull/832)
* Wd/tutorials ci by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/833](https://github.com/Farama-Foundation/PettingZoo/pull/833)
* Bug fixes for Issue #818 by @BolunDai0216 in [https://github.com/Farama-Foundation/PettingZoo/pull/836](https://github.com/Farama-Foundation/PettingZoo/pull/836)
* Update docs by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/837](https://github.com/Farama-Foundation/PettingZoo/pull/837)
* Fix ref to Gymnasium by @dsctt in [https://github.com/Farama-Foundation/PettingZoo/pull/839](https://github.com/Farama-Foundation/PettingZoo/pull/839)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.22.0…1.22.1](https://github.com/Farama-Foundation/PettingZoo/compare/1.22.0...1.22.1)

### 1.22.0

*Released on 2022-10-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.22.0) - [PyPI](https://pypi.org/project/pettingzoo/1.22.0/)*

Major API change: `done` -> `termination` and `truncation`, matching Gymnasium’s new API.
The dependency `gym` has been switched with `gymnasium`, which is maintained.

#### What’s Changed

* replace ‘done’ with ‘termination, truncation’ new logic by @5cat in [https://github.com/Farama-Foundation/PettingZoo/pull/802](https://github.com/Farama-Foundation/PettingZoo/pull/802)
* Update new Render API by @younik in [https://github.com/Farama-Foundation/PettingZoo/pull/800](https://github.com/Farama-Foundation/PettingZoo/pull/800)
* fix wrapper unwrapped thing by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/808](https://github.com/Farama-Foundation/PettingZoo/pull/808)
* Update Sphinx theme by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/804](https://github.com/Farama-Foundation/PettingZoo/pull/804)
* Update security permissions for GitHub workflows by @andrewtanJS in [https://github.com/Farama-Foundation/PettingZoo/pull/809](https://github.com/Farama-Foundation/PettingZoo/pull/809)
* Updated Waterworld by @BolunDai0216 in [https://github.com/Farama-Foundation/PettingZoo/pull/807](https://github.com/Farama-Foundation/PettingZoo/pull/807)
* Docs API Update by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/810](https://github.com/Farama-Foundation/PettingZoo/pull/810)
* Gymnasium dep by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/814](https://github.com/Farama-Foundation/PettingZoo/pull/814)

#### New Contributors

* @5cat made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/802](https://github.com/Farama-Foundation/PettingZoo/pull/802)
* @younik made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/800](https://github.com/Farama-Foundation/PettingZoo/pull/800)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.21.0…1.22.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.21.0...1.22.0)

### 1.21.0

*Released on 2022-09-24 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.21.0) - [PyPI](https://pypi.org/project/pettingzoo/1.21.0/)*

#### What’s Changed

1. As part of the Gym update to 0.26, the following change has been made:
   - `done` -> `termination` and `truncation`: The singular `done` signal has been changed to a `termination` and `truncation` signal, where `termination` dictates that the environment has ended due to meeting certain conditions, and `truncation` dictates that the environment has ended due to exceeding the time/frame limit.
2. Butterfly/Prospector, Classic/Mahjong, Classic/Doudizhu, Classic/Backgammon, Classic/Checkers has been pulled.
3. Some QOL improvements for development, such as moving pyright to `pre-commit` and enforcing pydocstyle.
4. Massive website upgrade.

#### List of Changes

* Fix concatvecenvs to work in proper process by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/763](https://github.com/Farama-Foundation/PettingZoo/pull/763)
* Fix RPS render issue by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/776](https://github.com/Farama-Foundation/PettingZoo/pull/776)
* Reduces the number of warnings by @pseudo-rnd-thoughts in [https://github.com/Farama-Foundation/PettingZoo/pull/777](https://github.com/Farama-Foundation/PettingZoo/pull/777)
* Pull Prospector by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/779](https://github.com/Farama-Foundation/PettingZoo/pull/779)
* Remove a bunch of envs by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/781](https://github.com/Farama-Foundation/PettingZoo/pull/781)
* Potentially fix 13 lines so it doesn’t take >6 hours to run by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/782](https://github.com/Farama-Foundation/PettingZoo/pull/782)
* Move Pyright to `pre-commit` + add `pydocstyle` by @kir0ul in [https://github.com/Farama-Foundation/PettingZoo/pull/737](https://github.com/Farama-Foundation/PettingZoo/pull/737)
* Update pre-commit config by @pseudo-rnd-thoughts in [https://github.com/Farama-Foundation/PettingZoo/pull/787](https://github.com/Farama-Foundation/PettingZoo/pull/787)
* Update docs website to Sphinx by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/780](https://github.com/Farama-Foundation/PettingZoo/pull/780)
* Update links to the new domain by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/789](https://github.com/Farama-Foundation/PettingZoo/pull/789)
* Truncation Update by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/767](https://github.com/Farama-Foundation/PettingZoo/pull/767)
* Update Gym version by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/788](https://github.com/Farama-Foundation/PettingZoo/pull/788)
* More truncation fixes by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/796](https://github.com/Farama-Foundation/PettingZoo/pull/796)
* Update simple_env.py by @FilipinoGambino in [https://github.com/Farama-Foundation/PettingZoo/pull/798](https://github.com/Farama-Foundation/PettingZoo/pull/798)
* Docs automation by @mgoulao in [https://github.com/Farama-Foundation/PettingZoo/pull/790](https://github.com/Farama-Foundation/PettingZoo/pull/790)

#### New Contributors

* @pseudo-rnd-thoughts made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/777](https://github.com/Farama-Foundation/PettingZoo/pull/777)
* @mgoulao made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/780](https://github.com/Farama-Foundation/PettingZoo/pull/780)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.20.1…1.21.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.20.1...1.21.0)

### 1.20.1

*Released on 2022-08-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.20.1) - [PyPI](https://pypi.org/project/pettingzoo/1.20.1/)*

Refer to the previous version (1.20.0) for list of changes, this version simply exists due to technical problems with publishing to PyPI.

### 1.20.0

*Released on 2022-08-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.20.0) - [PyPI](https://pypi.org/project/pettingzoo/1.20.0/)*

#### What’s Changed

* Black to pass master CI by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/734](https://github.com/Farama-Foundation/PettingZoo/pull/734)
* Refactor Pytest multiple calls to a single call by @kir0ul in [https://github.com/Farama-Foundation/PettingZoo/pull/731](https://github.com/Farama-Foundation/PettingZoo/pull/731)
* Change MPE rendering to use Pygame instead of pyglet #732  by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/738](https://github.com/Farama-Foundation/PettingZoo/pull/738)
* Remove pyglet and buggy dependency in Multiwalker by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/739](https://github.com/Farama-Foundation/PettingZoo/pull/739)
* Add EzPickle to MPE by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/741](https://github.com/Farama-Foundation/PettingZoo/pull/741)
* Fix incorrect observation dict key in documentation by @bkrl in [https://github.com/Farama-Foundation/PettingZoo/pull/743](https://github.com/Farama-Foundation/PettingZoo/pull/743)
* Temporarily remove waterworld from tests and also disable environment. by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/749](https://github.com/Farama-Foundation/PettingZoo/pull/749)
* Fix broken atari environment path by @manu-hoffmann in [https://github.com/Farama-Foundation/PettingZoo/pull/747](https://github.com/Farama-Foundation/PettingZoo/pull/747)
* Complete Atari Envs path fix by @jjshoots in [https://github.com/Farama-Foundation/PettingZoo/pull/750](https://github.com/Farama-Foundation/PettingZoo/pull/750)
* Correct MPE requirements to reflect PR #738 by @WillDudley in [https://github.com/Farama-Foundation/PettingZoo/pull/748](https://github.com/Farama-Foundation/PettingZoo/pull/748)

#### New Contributors

* @WillDudley made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/738](https://github.com/Farama-Foundation/PettingZoo/pull/738)
* @bkrl made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/743](https://github.com/Farama-Foundation/PettingZoo/pull/743)
* @manu-hoffmann made their first contribution in [https://github.com/Farama-Foundation/PettingZoo/pull/747](https://github.com/Farama-Foundation/PettingZoo/pull/747)

**Full Changelog**: [https://github.com/Farama-Foundation/PettingZoo/compare/1.19.1…1.20.0](https://github.com/Farama-Foundation/PettingZoo/compare/1.19.1...1.20.0)

### 1.19.1

*Released on 2022-06-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.19.1) - [PyPI](https://pypi.org/project/pettingzoo/1.19.1/)*

- Update Gym requirement version

### 1.19.0

*Released on 2022-06-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.19.0) - [PyPI](https://pypi.org/project/pettingzoo/1.19.0/)*

- Streamlined all envs to have consistent folder structures
- Added `info` as output of `reset` to be consistent with new Gym API

### 0.18.1: 1.18.1

*Released on 2022-04-29 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/0.18.1) - [PyPI](https://pypi.org/project/pettingzoo/0.18.1/)*

- Massive overhaul to Knight Archers Zombies, version bumped
- Changed Atari games to use minimal observation space by default, all versions bumped
- Large bug fix to all MAgent environments, versions bumped
- MAgent environments now have Windows binaries
- Removed Prison environment
- Multiwalker bug fix, version bumped
- Large number of test fixes
- Removed manual_control with new manual_policy method
- Converted seed method to argument to reset to match new Gym API

(The PettingZoo 1.18.0 release never existed due to technical issues)

### 1.17.0

*Released on 2022-03-15 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.17.0) - [PyPI](https://pypi.org/project/pettingzoo/1.17.0/)*

* Changed metadata naming scheme to match gym. In particular `render.modes` -> `render_modes` and `video.frames_per_second` -> `render_fps`
* Fixed bad pettingzoo import error messages caused by autodeprication logic

### 1.16.0

*Released on 2022-03-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.16.0) - [PyPI](https://pypi.org/project/pettingzoo/1.16.0/)*

* KAZ: Code rewrite and numerous fixes, added manual control capabililty
* Supports changes to seeding in gym 0.22.0
* Fixed prison state space, bumped version
* Fixed battlefield state space
* Increased default cycles in api tests (making them catch more errors than before)
* Added turn-based to parallel wrapper
* Moved magent render logic to Magent repo

### 1.15.0

*Released on 2022-01-28 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.15.0) - [PyPI](https://pypi.org/project/pettingzoo/1.15.0/)*

- Bug fixes to KAZ, pistonball, multiwalker, cooperative pong. Versions bumped.
- Removed logo from gather, version bumped.
- Added FPS attribute to all environments to make rendering easier.
- Multiwalker now uses pygame instead of pyglet for rendering
- Renamed to_parallel and from_parallel to aec_to_parallel and parallel_to_aec
- Added is_parallelizable metadata to ensure that the aec_to_parallel wrapper is not misused
- Fixed the API tests to better support agent generation

### 1.14.0

*Released on 2021-12-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.14.0) - [PyPI](https://pypi.org/project/pettingzoo/1.14.0/)*

-Bug fixes and partial redesign to pursuit environment logic and rendering. Environment is now learnable, version bumped
-Bug fixes and reward function redesign for cooperative pong environment, version bumped
-Ball moving into the left column due to physics engine imprecision in pistonball no longer gives additional reward, version bumped
-PyGame version bumped, no environment version bumps needed
-Python 3.10 support
-Fixed parallel API tests to allow environments without possible_agents

### 1.13.1

*Released on 2021-10-19 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.13.1) - [PyPI](https://pypi.org/project/pettingzoo/1.13.1/)*

* Fixed unnecessary warnings generated about observation and action spaces
* Upstreamed new rlcard version with new texas holdem no limit implementation, bumped version to v6
* Updated python chess dependency, bumped version to v5
* Dropped support for python 3.6, added official support for 3.9
* Various documentation fixes

### 1.12.0

*Released on 2021-10-08 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.12.0) - [PyPI](https://pypi.org/project/pettingzoo/1.12.0/)*

* API changes
  * new `observation_space(agent)`, `action_space(agent)` methods that retreive the static space for an agent
  * `possible_agents`, `observation_spaces`, `action_spaces` attributes made optional. Wrappers pass these attributes through if they exist.
  * parallel environment’s `agents` list contains agents to take next step, instead of agents that took previous step.
  * Generated agents now allowed, agents can be created any time during an episode. Note that agents cannot resurect, once they are done, they cannot be readded to the environment.
* Fixed unexpected behavior with close method in pursuit environment
* Removed pygame loading messages
* Fix pillow dependency issue
* Removed local ratio arg from pistonball environment
* Gym 0.21.0 support
* Better code formatting (isort, etc.)

### 1.11.1

*Released on 2021-08-19 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.11.1) - [PyPI](https://pypi.org/project/pettingzoo/1.11.1/)*

* Fix scipy and pyglet dependencies for sisl environments
* Fix pistonball rendering (no version bumps)
* Update rlcard to v1.0.4 with a fix for texas hold’em no limit; bump version

### 1.11.0

*Released on 2021-08-02 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.11.0) - [PyPI](https://pypi.org/project/pettingzoo/1.11.0/)*

-Upgraded to RLCard 1.0.3, bumped all versions. Also added support for num_players in RLcard based environments which can have variable numbers of players.
-Fixed Go and Chess observation spaces, bumped versions
-Minor Go rendering fix
-Fix PyGame dependency in classic (used for rendering)
-Fixed images being loaded into slow PyGame data structures, resulting in substantial speedups in certain Butterfly games (no version bump needed)
-Fix odd cache problem using RGB rendering in cooperative pong
-Misc fixes to tests and warning messages

### 1.10.0

*Released on 2021-07-17 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.10.0) - [PyPI](https://pypi.org/project/pettingzoo/1.10.0/)*

- Added continuous action support for MPE environments as an argument
- Added pixel art rendering for Texas Hold’em No Limit, Rock Paper Scissors and Go
- Fixed pixel art rendering in Connect Four
- Fixed bug in order of black/white pieces in Go observation space, bumped version
- Changed observation in cooperative pong to include entire screen, bumped version

### 1.9.0

*Released on 2021-06-12 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.9.0) - [PyPI](https://pypi.org/project/pettingzoo/1.9.0/)*

- Created no action timer for pong to encourage players to serve (before there was no penalty to stalling the game forever). Bumped version of all pong environments (pong, basketball_pong, volleyball_pong, foozpong, quadrapong)
- Fixed Multiwalker collision bug, bumped version
- Add state method to Magent and MPE
- Merged rock paper scissors and rock paper scissors lizard spock into a single environment that takes the number of actions as an argument, and adds the n_cycles argument to allow for a single game to be sequential. Bumped version
- Removed depricated env_done method
- Fixed order of channels in combined_arms observation
- Added pixel art based RGB rendering to connect four. This will also be added to rock paper scissors, Go and Texas Holdem in upcoming releases
- Moved pettingzoo CI test files outside of the repo
- Changed max cycles test to be more robust under agent death

### 1.8.2

*Released on 2021-05-14 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.2) - [PyPI](https://pypi.org/project/pettingzoo/1.8.2/)*

* fixed multiwalker bug, bumped environment version.
* Added support for custom render modes in render_test

### 1.8.1

*Released on 2021-04-16 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.1) - [PyPI](https://pypi.org/project/pettingzoo/1.8.1/)*

* Added argument to seed test to disable the seed()-reset() test. Docs updated.
* Minor changes to MAgent rendering

### 1.8.0

*Released on 2021-04-04 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.8.0) - [PyPI](https://pypi.org/project/pettingzoo/1.8.0/)*

* Fixed arbitrary calls to observe() in classic games (especially tictactoe and connect 4)
* Fixed documentation for tictactoe and pistonball

### 1.7.0

*Released on 2021-03-27 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.7.0) - [PyPI](https://pypi.org/project/pettingzoo/1.7.0/)*

* Fixed MAgent bugs and changed default to non-minimap mode, bumped versions.
* Fix transient installation error.

### 1.6.1

*Released on 2021-03-08 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.6.1) - [PyPI](https://pypi.org/project/pettingzoo/1.6.1/)*

Minor miscellaneous fixes and small feature additions:

* Added .unwrapped
* Minor fix to from_parallel
* removed warning from close()
* fixed random demo
* fixed prison manual control

### 1.6.0

*Released on 2021-02-21 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.6.0) - [PyPI](https://pypi.org/project/pettingzoo/1.6.0/)*

* Changed default values of max_cycles in pistonball, prison, prospector
* Changed pistonball default mode to continuous and changed default value for local_ratio
* Refactored externally facing tests and utils
* Bumped pymunk version to 6.0.0 and bumped versions of all environments which depend on pymunk
* Added state() and state_space to API, implemented methods in butterfly environments
* Various small bug fixes in butterfly environments.
* Documentation updates.

### 1.5.2

*Released on 2021-01-29 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.2) - [PyPI](https://pypi.org/project/pettingzoo/1.5.2/)*

Fix miscellaneous annoying loading messages for butterfly environments. Improvements to save_obs and related functionality. Fixes to KAZ.

### 1.5.1

*Released on 2021-01-13 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.1) - [PyPI](https://pypi.org/project/pettingzoo/1.5.1/)*

Fixes MPE rendering dependency, fixes minor left over dependencies on six, fixes issues when pickling Pistonball. No versions were bumped.

### 1.5.0

*Released on 2021-01-05 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.5.0) - [PyPI](https://pypi.org/project/pettingzoo/1.5.0/)*

Refactors tests to be generally usable by third party environments. Added average reward calculating util, and made minor improvements to random_demo and save_obs utils. Removed black death argument from KAZ (it’s now a wrapper in supersuit). Redid how illegal actions are handled in classic, by making observations dictionaries where one element is the observation and the other is a proper illegal action mask. Pistonball was refactored for readability, to run faster and to allow the number of pistons to be varied via argument. Waterworld was completely refactored with various major fixes. RLCard version was bumped (and includes bug fixes impacting environments). MAgent rendering looks much better now (versions not bumped). Major bug in the observation space of pursuit is fixed. Add Python 3.9 support. Update Gym version. Fixed multiwalker observation space, for good this time, and made large improvements to code quality. Removed NaN wrapper.

### 1.4.2

*Released on 2020-11-26 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.4.2) - [PyPI](https://pypi.org/project/pettingzoo/1.4.2/)*

Pistonball reward and miscellaneous problems. Fixed KAZ observation and rendering issues. Fix Cooperative Pong issues with rendering. Fixed default parameters in Hanabi. Fixed multiwalker rewards, added arguments. Changed combined_arms observation and rewards, tiger_deer rewards. Added more arguments to all MAgent environments.

### 1.4.0

*Released on 2020-11-07 - [GitHub](https://github.com/Farama-Foundation/PettingZoo/releases/tag/1.4.0) - [PyPI](https://pypi.org/project/pettingzoo/1.4.0/)*

General: Substantial API upgrades (see [https://www.pettingzoo.ml/api](https://www.pettingzoo.ml/api)), overhaul of the handling of agent death. In particular, the agents list now only contains live agents (agents which have not been done). Moved significant logic from wrappers to raw environment. Renamed max_frames to max_cycles and made the meaning of this argument consistent across all environments.

Atari: Fixed entombed_cooperative rewards, add support for custom ROM directory specification

Butterfly: Bug fixes in all environment, bumped PyGame and PyMunk versions

Classic: Bumped RLCard version, fixed default observation space for many environments depending on RLCard

SISL: Bug fixes in all environments

MAgent: Fixes to observation space of all environments

Bumped versions of all environments. There hopefully will be no more major API changes after this.

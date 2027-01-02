from collections import defaultdict

import gymnasium
import numpy as np
import pygame
from gymnasium import spaces
from gymnasium.utils import seeding

from pettingzoo.sisl.pursuit.utils import agent_utils, two_d_maps
from pettingzoo.sisl.pursuit.utils.agent_layer import AgentLayer
from pettingzoo.sisl.pursuit.utils.controllers import (
    PursuitPolicy,
    RandomPolicy,
    SingleActionPolicy,
)


class Pursuit:
    def __init__(
        self,
        x_size: int = 16,
        y_size: int = 16,
        max_cycles: int = 500,
        shared_reward: bool = True,
        n_evaders: int = 30,
        n_pursuers: int = 8,
        obs_range: int = 7,
        n_catch: int = 2,
        freeze_evaders: bool = False,
        evader_controller: PursuitPolicy | None = None,
        pursuer_controller: PursuitPolicy | None = None,
        tag_reward: float = 0.01,
        catch_reward: float = 5.0,
        urgency_reward: float = -0.1,
        surround: bool = True,
        render_mode=None,
        constraint_window: float = 1.0,
        center_box_size: tuple[int, int] | None = None,
    ):
        """In evade pursuit a set of pursuers must 'tag' a set of evaders.

        Required arguments:
            x_size, y_size: World size
            shared_reward: whether the rewards should be shared between all agents
            n_evaders
            n_pursuers
            obs_range: how far each agent can see
        Optional arguments:
        pursuer controller: stationary policy of ally pursuers
        evader controller: stationary policy of opponent evaders

        tag_reward: reward for 'tagging' a single evader

        max_cycles: after how many frames should the game end
        n_catch: how surrounded evader needs to be, before removal
        freeze_evaders: toggle evaders move or not
        catch_reward: reward for pursuer who catches an evader
        urgency_reward: reward added in each step
        surround: toggles surround condition for evader removal
        constraint_window: window in which agents can randomly spawn
        center_box_size: width and height of the center obstacle in grid cells
        """
        self.x_size = x_size
        self.y_size = y_size
        self.map_matrix = two_d_maps.rectangle_map(
            self.x_size, self.y_size, center_box_size=center_box_size
        )
        self.max_cycles = max_cycles
        self._seed()

        self.shared_reward = shared_reward
        self.local_ratio = 1.0 - float(self.shared_reward)

        self.n_evaders = n_evaders
        self.n_pursuers = n_pursuers
        self.num_agents = self.n_pursuers

        self.latest_reward_state = [0 for _ in range(self.num_agents)]
        self.latest_done_state = [False for _ in range(self.num_agents)]
        self.latest_obs = [None for _ in range(self.num_agents)]

        # can see 7 grids around them by default
        self.obs_range = obs_range
        # assert self.obs_range % 2 != 0, "obs_range should be odd"
        self.obs_offset = int((self.obs_range - 1) / 2)
        self.pursuers = agent_utils.create_agents(
            self.n_pursuers, self.map_matrix, self.obs_range, self.np_random
        )
        self.evaders = agent_utils.create_agents(
            self.n_evaders, self.map_matrix, self.obs_range, self.np_random
        )

        self.pursuer_layer = AgentLayer(x_size, y_size, self.pursuers)
        self.evader_layer = AgentLayer(x_size, y_size, self.evaders)

        self.n_catch = n_catch

        n_act_purs = self.pursuer_layer.get_nactions(0)
        n_act_ev = (
            self.evader_layer.get_nactions(0) if self.n_evaders > 0 else n_act_purs
        )

        self.freeze_evaders = freeze_evaders

        if self.freeze_evaders:
            self.evader_controller = (
                SingleActionPolicy(4)
                if evader_controller is None
                else evader_controller
            )
            self.pursuer_controller = (
                SingleActionPolicy(4)
                if pursuer_controller is None
                else pursuer_controller
            )
        else:
            self.evader_controller = (
                RandomPolicy(n_act_ev, self.np_random)
                if evader_controller is None
                else evader_controller
            )
            self.pursuer_controller = (
                RandomPolicy(n_act_purs, self.np_random)
                if pursuer_controller is None
                else pursuer_controller
            )

        self.current_agent_layer = np.zeros((x_size, y_size), dtype=np.int32)

        self.tag_reward = tag_reward

        self.catch_reward = catch_reward

        self.urgency_reward = urgency_reward

        self.ally_actions = np.zeros(n_act_purs, dtype=np.int32)
        self.opponent_actions = np.zeros(n_act_ev, dtype=np.int32)

        max_agents_overlap = max(self.n_pursuers, self.n_evaders)
        self.action_space = [
            spaces.Discrete(n_act_purs) for _ in range(self.n_pursuers)
        ]

        self.observation_space = [
            spaces.Box(
                low=0,
                high=max_agents_overlap,
                shape=(self.obs_range, self.obs_range, 3),
                dtype=np.float32,
            )
            for _ in range(self.n_pursuers)
        ]
        self.state_space = spaces.Box(
            low=0,
            high=max_agents_overlap,
            shape=(self.y_size, self.x_size, 3),
            dtype=np.float32,
        )
        self.act_dims = [n_act_purs for i in range(self.n_pursuers)]

        self.evaders_gone = np.array([False for i in range(self.n_evaders)])

        self.surround = surround

        self.render_mode = render_mode
        self.screen = None
        if not 0.0 <= constraint_window <= 1.0:
            raise ValueError("constraint_window must be between 0 and 1")
        self.constraint_window = constraint_window

        self.surround_mask = np.array([[-1, 0], [1, 0], [0, 1], [0, -1]])

        self.model_state = np.zeros((4,) + self.map_matrix.shape, dtype=np.float32)
        self.model_state[0] = self.map_matrix
        self._wall_mask = np.abs(self.map_matrix).astype(np.float32)
        self.pixel_scale = 30

        self.frames = 0
        self.reset()

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def action_space(self, agent):
        return self.action_spaces[agent]

    def close(self):
        if self.screen is not None:
            pygame.quit()
            self.screen = None

    #################################################################
    # The functions below are the interface with MultiAgentSiulator #
    #################################################################

    @property
    def agents(self):
        return self.pursuers

    def _seed(self, seed=None):
        self.np_random, seed_ = seeding.np_random(seed)
        try:
            policies = [self.evader_controller, self.pursuer_controller]
            for policy in policies:
                try:
                    policy.set_rng(self.np_random)
                except AttributeError:
                    pass
        except AttributeError:
            pass

        return [seed_]

    def get_param_values(self):
        return self.__dict__

    def reset(self):
        self.evaders_gone.fill(False)

        # agents spawn in a window at a random position on the map, which is
        # at least one cell wide and is drawn again if it only covers obstacles
        for _ in range(1000):
            x_window_start = self.np_random.uniform(0.0, 1.0 - self.constraint_window)
            y_window_start = self.np_random.uniform(0.0, 1.0 - self.constraint_window)
            xlb = int(self.x_size * x_window_start)
            xub = max(
                int(self.x_size * (x_window_start + self.constraint_window)), xlb + 1
            )
            ylb = int(self.y_size * y_window_start)
            yub = max(
                int(self.y_size * (y_window_start + self.constraint_window)), ylb + 1
            )
            if np.any(self.map_matrix[xlb:xub, ylb:yub] != -1):
                break
        else:
            raise ValueError(
                f"Could not find a spawn window of constraint_window={self.constraint_window} "
                "that is not fully covered by obstacles"
            )
        constraints = [[xlb, xub], [ylb, yub]]

        self.pursuers = agent_utils.create_agents(
            self.n_pursuers,
            self.map_matrix,
            self.obs_range,
            self.np_random,
            randinit=True,
            constraints=constraints,
        )
        self.pursuer_layer = AgentLayer(self.x_size, self.y_size, self.pursuers)

        self.evaders = agent_utils.create_agents(
            self.n_evaders,
            self.map_matrix,
            self.obs_range,
            self.np_random,
            randinit=True,
            constraints=constraints,
        )
        self.evader_layer = AgentLayer(self.x_size, self.y_size, self.evaders)

        self.latest_reward_state = [0 for _ in range(self.num_agents)]
        self.latest_done_state = [False for _ in range(self.num_agents)]
        self.latest_obs = [None for _ in range(self.num_agents)]

        self.model_state[0] = self.map_matrix
        self.model_state[1] = self.pursuer_layer.get_state_matrix()
        self.model_state[2] = self.evader_layer.get_state_matrix()

        self.frames = 0

        return self.safely_observe(0)

    def step(self, action, agent_id, is_last):
        agent_layer = self.pursuer_layer
        opponent_layer = self.evader_layer
        opponent_controller = self.evader_controller

        # actual action application, change the pursuer layer
        pos = agent_layer.get_position(agent_id)
        px, py = int(pos[0]), int(pos[1])
        agent_layer.move_agent(agent_id, action)
        nx, ny = int(pos[0]), int(pos[1])
        if px != nx or py != ny:
            self.model_state[1, px, py] -= 1.0
            self.model_state[1, nx, ny] += 1.0

        self.latest_reward_state = self.reward() / self.num_agents

        if is_last:
            # Possibly change the evader layer
            ev_remove, pr_remove, pursuers_who_remove = self.remove_agents()
            if ev_remove > 0:
                self.model_state[2] = self.evader_layer.get_state_matrix()

            for i in range(opponent_layer.n_agents()):
                # controller input should be an observation, but doesn't matter right now
                a = opponent_controller.act(self.model_state)
                epos = opponent_layer.get_position(i)
                ex, ey = int(epos[0]), int(epos[1])
                opponent_layer.move_agent(i, a)
                nex, ney = int(epos[0]), int(epos[1])
                if ex != nex or ey != ney:
                    self.model_state[2, ex, ey] -= 1.0
                    self.model_state[2, nex, ney] += 1.0

            self.latest_reward_state += self.catch_reward * pursuers_who_remove
            self.latest_reward_state += self.urgency_reward
            self.frames = self.frames + 1

        global_val = self.latest_reward_state.mean()
        local_val = self.latest_reward_state
        self.latest_reward_state = (
            self.local_ratio * local_val + (1 - self.local_ratio) * global_val
        )

        if self.render_mode == "human":
            self.render()

    def draw_model_state(self):
        # -1 is building pixel flag
        x_len, y_len = self.model_state[0].shape
        for x in range(x_len):
            for y in range(y_len):
                pos = pygame.Rect(
                    self.pixel_scale * x,
                    self.pixel_scale * y,
                    self.pixel_scale,
                    self.pixel_scale,
                )
                col = (0, 0, 0)
                if self.model_state[0][x][y] == -1:
                    col = (255, 255, 255)
                pygame.draw.rect(self.screen, col, pos)

    def draw_pursuers_observations(self):
        for i in range(self.pursuer_layer.n_agents()):
            x, y = self.pursuer_layer.get_position(i)
            patch = pygame.Surface(
                (self.pixel_scale * self.obs_range, self.pixel_scale * self.obs_range)
            )
            patch.set_alpha(128)
            patch.fill((255, 152, 72))
            ofst = self.obs_range / 2.0
            self.screen.blit(
                patch,
                (
                    self.pixel_scale * (x - ofst + 1 / 2),
                    self.pixel_scale * (y - ofst + 1 / 2),
                ),
            )

    def draw_agent_square(self, x, y, col):
        # draw a square slightly smaller than the grid box, centered in the cell
        size = int(self.pixel_scale * 0.8)
        offset = (self.pixel_scale - size) // 2
        rect = pygame.Rect(
            int(self.pixel_scale * x) + offset,
            int(self.pixel_scale * y) + offset,
            size,
            size,
        )
        pygame.draw.rect(self.screen, col, rect)

    def draw_pursuers(self):
        for i in range(self.pursuer_layer.n_agents()):
            x, y = self.pursuer_layer.get_position(i)
            self.draw_agent_square(x, y, (255, 0, 0))

    def draw_evaders(self):
        for i in range(self.evader_layer.n_agents()):
            x, y = self.evader_layer.get_position(i)
            self.draw_agent_square(x, y, (0, 0, 255))

    def draw_agent_count(self, x, y, count, font, col):
        if count < 1:
            return
        count_text = str(count) if count < 10 else "+"
        text = font.render(count_text, True, col)
        # Center on the cell. Blitting at the cell center puts the glyph's
        # top-left corner there, which hangs it into the neighbouring cells.
        center = (
            self.pixel_scale * x + self.pixel_scale // 2,
            self.pixel_scale * y + self.pixel_scale // 2,
        )
        self.screen.blit(text, text.get_rect(center=center))

    def draw_agent_counts(self):
        font = pygame.font.SysFont("Comic Sans MS", self.pixel_scale * 2 // 3)

        agent_positions = defaultdict(int)
        evader_positions = defaultdict(int)

        for i in range(self.evader_layer.n_agents()):
            x, y = self.evader_layer.get_position(i)
            evader_positions[(x, y)] += 1

        for i in range(self.pursuer_layer.n_agents()):
            x, y = self.pursuer_layer.get_position(i)
            agent_positions[(x, y)] += 1

        for (x, y), count in evader_positions.items():
            self.draw_agent_count(x, y, count, font, (255, 255, 255))

        for (x, y), count in agent_positions.items():
            self.draw_agent_count(x, y, count, font, (255, 255, 255))

    def render(self):
        if self.render_mode is None:
            gymnasium.logger.warn(
                "You are calling render method without specifying any render mode."
            )
            return None

        if self.screen is None:
            pygame.font.init()
            if self.render_mode == "human":
                pygame.display.init()
                self.screen = pygame.display.set_mode(
                    (self.pixel_scale * self.x_size, self.pixel_scale * self.y_size)
                )
                pygame.display.set_caption("Pursuit")
            else:
                self.screen = pygame.Surface(
                    (self.pixel_scale * self.x_size, self.pixel_scale * self.y_size)
                )

        self.draw_model_state()

        self.draw_pursuers_observations()

        self.draw_evaders()
        self.draw_pursuers()
        self.draw_agent_counts()

        observation = pygame.surfarray.pixels3d(self.screen)
        new_observation = np.copy(observation)
        del observation
        if self.render_mode == "human":
            pygame.event.pump()
            pygame.display.update()
        return (
            np.transpose(new_observation, axes=(1, 0, 2))
            if self.render_mode == "rgb_array"
            else None
        )

    def save_image(self, file_name):
        if self.render_mode is not None:
            self.render()
        else:
            if self.screen is None:
                pygame.font.init()
                self.screen = pygame.Surface(
                    (self.pixel_scale * self.x_size, self.pixel_scale * self.y_size)
                )
            self.draw_model_state()
            self.draw_pursuers_observations()
            self.draw_evaders()
            self.draw_pursuers()
            self.draw_agent_counts()
        pygame.image.save(self.screen, file_name)

    def reward(self):
        es = self.evader_layer.get_state_matrix()  # evader positions
        rewards = [
            self.tag_reward
            * np.sum(
                es[
                    np.clip(
                        self.pursuer_layer.get_position(i)[0]
                        + self.surround_mask[:, 0],
                        0,
                        self.x_size - 1,
                    ),
                    np.clip(
                        self.pursuer_layer.get_position(i)[1]
                        + self.surround_mask[:, 1],
                        0,
                        self.y_size - 1,
                    ),
                ]
            )
            for i in range(self.n_pursuers)
        ]
        return np.array(rewards)

    @property
    def is_terminal(self):
        # ev = self.evader_layer.get_state_matrix()  # evader positions
        # if np.sum(ev) == 0.0:
        if self.evader_layer.n_agents() == 0:
            return True
        return False

    def update_ally_controller(self, controller):
        self.ally_controller = controller

    def update_opponent_controller(self, controller):
        self.opponent_controller = controller

    def n_agents(self):
        return self.pursuer_layer.n_agents()

    def safely_observe(self, i):
        agent_layer = self.pursuer_layer
        obs = self.collect_obs(agent_layer, i)
        return obs

    def state(self):
        # the global state is the same as the observations, but covers the
        # whole map instead of an obs_range crop around each agent
        state = np.abs(self.model_state[0:3])
        return np.swapaxes(state, 2, 0)

    def collect_obs(self, agent_layer, i):
        if not 0 <= i < self.n_agents():
            raise AssertionError("bad index")
        return self.collect_obs_by_idx(agent_layer, i)

    def collect_obs_by_idx(self, agent_layer, agent_idx):
        # returns a flattened array of all the observations
        obs = np.zeros((3, self.obs_range, self.obs_range), dtype=np.float32)
        obs[0].fill(1.0)  # border walls set to -0.1?
        pos = agent_layer.get_position(agent_idx)
        xlo, xhi, ylo, yhi, xolo, xohi, yolo, yohi = self.obs_clip(pos[0], pos[1])

        obs[0, xolo:xohi, yolo:yohi] = self._wall_mask[xlo:xhi, ylo:yhi]
        obs[1:3, xolo:xohi, yolo:yohi] = self.model_state[1:3, xlo:xhi, ylo:yhi]
        return obs

    def obs_clip(self, x, y):
        x = int(x)
        y = int(y)
        obs_offset = self.obs_offset
        x_max = self.x_size - 1
        y_max = self.y_size - 1

        xld = x - obs_offset
        xhd = x + obs_offset
        yld = y - obs_offset
        yhd = y + obs_offset

        if xld >= 0:
            xlo = min(xld, x_max)
            xolo = 0
        else:
            xlo = 0
            xolo = obs_offset if xld < -obs_offset else -xld
        xhi = max(0, min(xhd, x_max))

        if yld >= 0:
            ylo = min(yld, y_max)
            yolo = 0
        else:
            ylo = 0
            yolo = obs_offset if yld < -obs_offset else -yld
        yhi = max(0, min(yhd, y_max))

        xohi = xolo + (xhi - xlo)
        yohi = yolo + (yhi - ylo)
        return xlo, xhi + 1, ylo, yhi + 1, xolo, xohi + 1, yolo, yohi + 1

    def remove_agents(self):
        """Remove agents that are caught.

        Return tuple (n_evader_removed, n_pursuer_removed, purs_sur)
        purs_sur: bool array, which pursuers surrounded an evader
        """
        purs_sur = np.zeros(self.n_pursuers, dtype=bool)
        n_evaders_alive = self.evader_layer.n_agents()
        if n_evaders_alive == 0:
            return 0, 0, purs_sur

        n_pursuer_removed = 0
        n_evader_removed = 0
        removed_evade = []
        removed_pursuit = []

        ai = 0
        rems = 0
        pursuers = self.model_state[1]
        x_max = self.x_size - 1
        y_max = self.y_size - 1
        evaders_gone = self.evaders_gone
        if self.surround:
            for i in range(self.n_evaders):
                if evaders_gone[i]:
                    continue
                pos = self.evader_layer.get_position(ai)
                x, y = int(pos[0]), int(pos[1])
                surrounded = 0
                if x > 0 and pursuers[x - 1, y] > 0:
                    surrounded += 1
                if x < x_max and pursuers[x + 1, y] > 0:
                    surrounded += 1
                if y < y_max and pursuers[x, y + 1] > 0:
                    surrounded += 1
                if y > 0 and pursuers[x, y - 1] > 0:
                    surrounded += 1
                if surrounded == self.need_to_surround(x, y):
                    removed_evade.append(ai - rems)
                    evaders_gone[i] = True
                    rems += 1
                    for j in range(self.n_pursuers):
                        if purs_sur[j]:
                            continue
                        ppos = self.pursuer_layer.get_position(j)
                        if abs(int(ppos[0]) - x) + abs(int(ppos[1]) - y) == 1:
                            purs_sur[j] = True
                ai += 1
        else:
            n_catch = self.n_catch
            for i in range(self.n_evaders):
                if evaders_gone[i]:
                    continue
                pos = self.evader_layer.get_position(ai)
                x, y = int(pos[0]), int(pos[1])
                if pursuers[x, y] >= n_catch:
                    removed_evade.append(ai - rems)
                    evaders_gone[i] = True
                    rems += 1
                    for j in range(self.n_pursuers):
                        if purs_sur[j]:
                            continue
                        ppos = self.pursuer_layer.get_position(j)
                        if int(ppos[0]) == x and int(ppos[1]) == y:
                            purs_sur[j] = True
                ai += 1

        for ridx in removed_evade:
            self.evader_layer.remove_agent(ridx)
            n_evader_removed += 1
        for ridx in removed_pursuit:
            self.pursuer_layer.remove_agent(ridx)
            n_pursuer_removed += 1
        return n_evader_removed, n_pursuer_removed, purs_sur

    def need_to_surround(self, x, y):
        """Compute the number of surrounding grid cells.

        Compute the number of surrounding grid cells in x,y position that are open
        (no wall or obstacle)
        """
        x = int(x)
        y = int(y)
        x_max = self.x_size - 1
        y_max = self.y_size - 1
        walls = self.model_state[0]
        tosur = 4
        if x == 0 or x == x_max:
            tosur -= 1
        if y == 0 or y == y_max:
            tosur -= 1
        if x > 0 and walls[x - 1, y] == -1:
            tosur -= 1
        if x < x_max and walls[x + 1, y] == -1:
            tosur -= 1
        if y < y_max and walls[x, y + 1] == -1:
            tosur -= 1
        if y > 0 and walls[x, y - 1] == -1:
            tosur -= 1
        return tosur

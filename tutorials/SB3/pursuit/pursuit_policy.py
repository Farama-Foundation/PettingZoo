"""A scripted Pursuit policy that catches all evaders.

The policy is a central controller that knows the positions of all agents. In
each cycle it assigns teams of pursuers to evaders. A team has one pursuer per
free cell next to the evader, and the evader that can be surrounded first gets
its team first. Each pursuer then moves along a shortest path to its cell.
Pursuers without a team follow the nearest evader.

Evaders move at most one cell per cycle, so a team that has reached its evader
can follow each of its moves. Nothing is trained.

Usage::

    python pursuit_policy.py --episodes 50
    python pursuit_policy.py --gif docs/environments/sisl/sisl_pursuit.gif

Actions are Discrete(5): 0 = left, 1 = right, 2 = down, 3 = up, 4 = stay.
"""

from __future__ import annotations

import argparse

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import lil_array
from scipy.sparse.csgraph import shortest_path

from pettingzoo import make

MOVES = np.array([[-1, 0], [1, 0], [0, 1], [0, -1], [0, 0]])


class PursuitPolicy:
    """Assign teams of pursuers to evaders and surround them."""

    def __init__(self, walls: np.ndarray):
        """Compute the distances between all cells.

        Args:
            walls: boolean map with shape (x_size, y_size), true for obstacles
        """
        self.free = ~walls
        graph = lil_array((walls.size, walls.size))
        for cell in np.argwhere(self.free):
            for neighbor in self.free_neighbors(cell):
                graph[self.index(cell), self.index(neighbor)] = 1
        self.distances = shortest_path(graph.tocsr(), unweighted=True)

    def index(self, cells: np.ndarray) -> np.ndarray:
        """Flat index of one cell or of an array of cells."""
        return np.asarray(cells) @ np.array([self.free.shape[1], 1])

    def free_neighbors(self, cell: np.ndarray) -> np.ndarray:
        """Cells next to a cell that a pursuer can enter."""
        cells = cell + MOVES[:4]
        cells = cells[((cells >= 0) & (cells < self.free.shape)).all(axis=1)]
        return cells[self.free[cells[:, 0], cells[:, 1]]]

    def targets(self, pursuers: np.ndarray, evaders: np.ndarray) -> np.ndarray:
        """Choose the cell that each pursuer moves to."""
        targets = pursuers.copy()
        idle = np.arange(len(pursuers))
        remaining = list(evaders)
        while len(idle) and remaining:
            teams = []
            for number, evader in enumerate(remaining):
                cells = self.free_neighbors(evader)
                if len(cells) > len(idle):
                    continue
                costs = self.distances[
                    np.ix_(self.index(pursuers[idle]), self.index(cells))
                ]
                members, places = linear_sum_assignment(costs)
                cost = costs[members, places]
                teams.append((cost.max(), cost.sum(), number, members, cells[places]))
            if not teams:
                break
            _, _, number, members, cells = min(teams, key=lambda team: team[:3])
            targets[idle[members]] = cells
            idle = np.delete(idle, members)
            remaining.pop(number)
        for pursuer in idle:
            start = self.index(pursuers[pursuer])
            targets[pursuer] = min(
                evaders, key=lambda evader: self.distances[start, self.index(evader)]
            )
        return targets

    def act(self, pursuers: np.ndarray, evaders: np.ndarray) -> list[int]:
        """Choose one action per pursuer."""
        actions = []
        for cell, target in zip(pursuers, self.targets(pursuers, evaders)):
            goal = self.index(target)
            distances = [
                self.distances[self.index(new_cell), goal]
                if (new_cell >= 0).all()
                and (new_cell < self.free.shape).all()
                and self.free[tuple(new_cell)]
                else np.inf
                for new_cell in cell + MOVES
            ]
            actions.append(int(np.argmin(distances)))
        return actions


def positions(layer) -> np.ndarray:
    """Positions of all agents of a layer, with shape (agents, 2)."""
    return np.array([layer.get_position(i) for i in range(layer.n_agents())])


def run_episode(
    seed: int, scripted: bool = True, frames: list | None = None
) -> tuple[float, int, int]:
    """Play one episode. Returns (reward per pursuer, cycles, evaders left)."""
    env = make(
        "parallel",
        "sisl/pursuit-v6",
        render_mode=None if frames is None else "rgb_array",
    )
    env.reset(seed=seed)
    game = env.unwrapped.env
    policy = PursuitPolicy(game.map_matrix == -1)
    rng = np.random.default_rng(seed)
    total = 0.0
    cycles = 0
    while env.agents:
        if scripted:
            actions = policy.act(
                positions(game.pursuer_layer), positions(game.evader_layer)
            )
        else:
            actions = rng.integers(0, 5, len(env.agents)).tolist()
        if frames is not None:
            frames.append(env.render())
        _, rewards, _, _, _ = env.step(dict(zip(env.agents, actions)))
        total += float(np.mean(list(rewards.values())))
        cycles += 1
    if frames is not None:
        frames.append(env.render())
    evaders_left = game.evader_layer.n_agents()
    env.close()
    return total, cycles, evaders_left


def write_gif(path: str, seed: int, duration: int) -> None:
    """Write a GIF of one episode, with a small palette to keep the file small."""
    from PIL import Image

    frames: list = []
    reward, cycles, evaders_left = run_episode(seed, frames=frames)
    images = [
        Image.fromarray(frame).quantize(16, dither=Image.Dither.NONE)
        for frame in frames
    ]
    images[0].save(
        path, save_all=True, append_images=images[1:], duration=duration, loop=0
    )
    print(
        f"wrote {path}: seed {seed}, reward {reward:.2f}, {cycles} cycles, "
        f"{evaders_left} evaders left"
    )


def main() -> None:
    """Evaluate the policy against random actions, or write a GIF."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=50)
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument(
        "--gif", type=str, default=None, help="write a GIF of one episode"
    )
    parser.add_argument("--gif-seed", type=int, default=0)
    parser.add_argument("--gif-duration", type=int, default=150, help="ms per frame")
    args = parser.parse_args()

    if args.gif:
        write_gif(args.gif, args.gif_seed, args.gif_duration)
        return

    seeds = range(args.seed_start, args.seed_start + args.episodes)
    print(f"seeds {seeds.start}..{seeds.stop - 1}")
    for name, scripted in (("scripted", True), ("random", False)):
        results = np.array([run_episode(seed, scripted) for seed in seeds])
        reward, cycles, evaders_left = results.mean(axis=0)
        print(
            f"  {name}: reward {reward:.2f} +- {results[:, 0].std():.2f}, "
            f"{cycles:.1f} cycles, {evaders_left:.1f} evaders left, all caught in "
            f"{int((results[:, 2] == 0).sum())}/{args.episodes} episodes"
        )


if __name__ == "__main__":
    main()

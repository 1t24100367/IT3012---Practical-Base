# agent.py
import random
from collections import deque
import heapq

class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # If standing directly on food, or just wander / move towards coordinates
        pos = percept['agent_pos']
        # Simple heuristic or fallback random sweep
        return random.choice(self.actions_pool)


class SimpleReflexAgent:
    """Reacts purely to the current percept. No memory of the past."""

    def sense_and_act(self, percept):
        if percept['food_here']:
            return 'Up'          # arbitrary safe default move
        if percept['wall_ahead']:
            return 'Left'        # "turn" — try a different direction
        return 'Up'              # no wall, no food — keep moving forward


class ModelBasedAgent:
    """Remembers which directions it has already tried since the last successful move."""

    def __init__(self):
        self.last_action = None
        self.tried_directions = set()

    def sense_and_act(self, percept):
        directions = ['Up', 'Right', 'Down', 'Left']

        if percept['wall_ahead'] and self.last_action:
            self.tried_directions.add(self.last_action)

        if percept['food_here']:
            action = self.last_action or 'Up'
        elif percept['wall_ahead']:
            action = next((d for d in directions if d not in self.tried_directions), None)
            if action is None:
                self.tried_directions.clear()
                action = 'Up'
        else:
            self.tried_directions.clear()
            action = self.last_action or 'Up'

        self.last_action = action
        return action
    
    
    #lab3
class SearchAgent:
    """Uses BFS, DFS, or UCS to plan a path to the nearest food before acting."""

    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'  # Change to 'DFS' or 'UCS' to compare

    def get_neighbors(self, pos, walls, grid_size):
        """Returns valid (action, new_pos) pairs from a given position."""
        x, y = pos
        width, height = grid_size
        moves = {
            'Up': (x, y + 1),
            'Down': (x, y - 1),
            'Left': (x - 1, y),
            'Right': (x + 1, y)
        }
        neighbors = []
        for action, new_pos in moves.items():
            nx, ny = new_pos
            if 0 <= nx < width and 0 <= ny < height and new_pos not in walls:
                neighbors.append((action, new_pos))
        return neighbors

    def bfs_search(self, start, goal, walls, grid_size):
        frontier = deque([(start, [])])
        reached = {start}

        while frontier:
            pos, path = frontier.popleft()
            if pos == goal:
                return path
            for action, new_pos in self.get_neighbors(pos, walls, grid_size):
                if new_pos not in reached:
                    reached.add(new_pos)
                    frontier.append((new_pos, path + [action]))
        return None

    def dfs_search(self, start, goal, walls, grid_size):
        frontier = [(start, [])]
        reached = {start}

        while frontier:
            pos, path = frontier.pop()
            if pos == goal:
                return path
            for action, new_pos in self.get_neighbors(pos, walls, grid_size):
                if new_pos not in reached:
                    reached.add(new_pos)
                    frontier.append((new_pos, path + [action]))
        return None

    def ucs_search(self, start, goal, walls, grid_size):
        frontier = [(0, start, [])]  # (cost, position, path)
        reached = {start: 0}

        while frontier:
            cost, pos, path = heapq.heappop(frontier)
            if pos == goal:
                return path
            for action, new_pos in self.get_neighbors(pos, walls, grid_size):
                new_cost = cost + 1  # Each step costs 1
                if new_pos not in reached or new_cost < reached[new_pos]:
                    reached[new_pos] = new_cost
                    heapq.heappush(frontier, (new_cost, new_pos, path + [action]))
        return None

    def find_closest_food(self, agent_pos, all_food):
        """Picks the food pellet with smallest Manhattan distance."""
        if not all_food:
            return None
        return min(all_food, key=lambda f: abs(f[0] - agent_pos[0]) + abs(f[1] - agent_pos[1]))

    def sense_and_act(self, percept):
        if not self.plan:
            start = tuple(percept['agent_pos'])
            walls = set(tuple(w) for w in percept['walls'])
            grid_size = percept['grid_size']
            all_food = [tuple(f) for f in percept['all_food']]

            goal = self.find_closest_food(start, all_food)
            if goal is None:
                return 'Up'  # No food left, just move

            if self.active_algo == 'BFS':
                path = self.bfs_search(start, goal, walls, grid_size)
            elif self.active_algo == 'DFS':
                path = self.dfs_search(start, goal, walls, grid_size)
            elif self.active_algo == 'UCS':
                path = self.ucs_search(start, goal, walls, grid_size)
            else:
                path = None

            self.plan = path if path else ['Up']

        return self.plan.pop(0)
        
        
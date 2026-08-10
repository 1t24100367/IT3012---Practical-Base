# agent.py
import random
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
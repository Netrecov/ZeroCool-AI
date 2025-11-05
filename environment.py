import random

class Environment:
    def __init__(self, width=500, height=500, num_walls=200):
        self.width = width
        self.height = height
        self.num_walls = num_walls
        self.walls = set()
        self.goal = None
        self.generate_walls_and_goal()

    def generate_walls_and_goal(self):
        self.walls.clear()
        while len(self.walls) < self.num_walls:
            wall_pos = (random.randint(0, self.width - 1), random.randint(0, self.height - 1))
            self.walls.add(wall_pos)

        while True:
            goal_pos = (random.randint(0, self.width - 1), random.randint(0, self.height - 1))
            if goal_pos not in self.walls:
                self.goal = goal_pos
                break

    def move(self, pos, action):
        x, y = pos
        if action == 'up': y -= 1
        elif action == 'down': y += 1
        elif action == 'left': x -= 1
        elif action == 'right': x += 1
        new_pos = (x, y)

        if (0 <= x < self.width and 0 <= y < self.height) and new_pos not in self.walls:
            return new_pos
        else:
            return pos

    def get_reward(self, pos):
        if pos == self.goal:
            return 1.0
        elif pos in self.walls:
            return -1.0
        else:
            return -0.1

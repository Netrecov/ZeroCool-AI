import random

class SecurityEnvironment:
    def __init__(self, width=500, height=500, num_threats=300, num_suspicious=500, num_protected=200, num_safe=100):
        self.width = width
        self.height = height
        self.goal = None  # Optional
        self.threats = set()
        self.suspicious = set()
        self.protected = set()
        self.safe_zones = set()
        self.generate_environment(num_threats, num_suspicious, num_protected, num_safe)

    def generate_environment(self, num_threats, num_suspicious, num_protected, num_safe):
        all_positions = [(x, y) for x in range(self.width) for y in range(self.height)]
        random.shuffle(all_positions)

        def take(n):
            out = set(all_positions[:n])
            del all_positions[:n]
            return out

        self.threats = take(num_threats)
        self.suspicious = take(num_suspicious)
        self.protected = take(num_protected)
        self.safe_zones = take(num_safe)

    def get_cell_type(self, pos):
        if pos in self.threats:
            return 'threat'
        elif pos in self.suspicious:
            return 'suspicious'
        elif pos in self.protected:
            return 'protected'
        elif pos in self.safe_zones:
            return 'safe'
        return 'normal'

    def get_reward(self, pos):
        cell = self.get_cell_type(pos)
        if cell == 'threat':
            self.threats.remove(pos)
            return 10
        elif cell == 'suspicious':
            return 5
        elif cell == 'protected':
            return -5
        elif cell == 'safe':
            return -1
        return -0.1

    def move(self, pos, action):
        x, y = pos
        if action == 'up' and y > 0:
            y -= 1
        elif action == 'down' and y < self.height - 1:
            y += 1
        elif action == 'left' and x > 0:
            x -= 1
        elif action == 'right' and x < self.width - 1:
            x += 1
        return (x, y)

import random
import json
import os
from utils import log_diary

class SecurityAgent:
    def __init__(self, env, q_table_path='q_table.json'):
        self.env = env
        self.actions = ['up', 'down', 'left', 'right']
        self.q_table_path = q_table_path
        self.q_table = self.load_q_table()
        self.learning_rate = 0.1
        self.discount = 0.9
        self.epsilon = 1.0
        self.min_epsilon = 0.01
        self.epsilon_decay = 0.995

    def load_q_table(self):
        if os.path.exists(self.q_table_path):
            with open(self.q_table_path, 'r') as f:
                return json.load(f)
        return {}

    def save_q_table(self):
        with open(self.q_table_path, 'w') as f:
            json.dump(self.q_table, f)

    def get_q(self, state, action):
        return self.q_table.get(str(state), {}).get(action, 0.0)

    def set_q(self, state, action, value):
        self.q_table.setdefault(str(state), {})[action] = value

    def choose_action(self, state):
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        else:
            q_values = {a: self.get_q(state, a) for a in self.actions}
            max_q = max(q_values.values())
            best_actions = [a for a, q in q_values.items() if q == max_q]
            return random.choice(best_actions)

    def learn(self, state, action, reward, next_state):
        old_q = self.get_q(state, action)
        future_q = max([self.get_q(next_state, a) for a in self.actions])
        new_q = old_q + self.learning_rate * (reward + self.discount * future_q - old_q)
        self.set_q(state, action, new_q)

    def step(self, state):
        action = self.choose_action(state)
        new_state = self.env.move(state, action)
        reward = self.env.get_reward(new_state)
        self.learn(state, action, reward, new_state)

        cell = self.env.get_cell_type(new_state)
        if cell == 'threat':
            log_diary(f"[ZeroCool] Threat detected and neutralized at {new_state}")
        elif cell == 'suspicious':
            log_diary(f"[ZeroCool] Investigated suspicious activity at {new_state}")
        elif cell == 'protected':
            log_diary(f"[ZeroCool] Warning: Entered protected system at {new_state}")
        elif cell == 'safe':
            log_diary(f"[ZeroCool] Passed through a safe zone at {new_state}")

        return new_state, reward

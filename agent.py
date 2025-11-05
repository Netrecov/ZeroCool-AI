import pickle
import os
import random

class Agent:
    def __init__(self, environment, data_dir="data", learning_rate=0.1, discount=0.95,
                 epsilon=1.0, epsilon_decay=0.995, min_epsilon=0.1):
        self.env = environment
        self.q_table = {}
        self.data_dir = data_dir
        self.q_table_file = os.path.join(data_dir, "q_table.pkl")
        self.learning_rate = learning_rate
        self.discount = discount
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon
        self.actions = ['up', 'down', 'left', 'right']

        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        self.load_q_table()

    def load_q_table(self):
        if os.path.exists(self.q_table_file):
            with open(self.q_table_file, "rb") as f:
                self.q_table = pickle.load(f)
        else:
            self.q_table = {}

    def save_q_table(self):
        with open(self.q_table_file, "wb") as f:
            pickle.dump(self.q_table, f)

    def get_state_key(self, state):
        return str(state)

    def get_best_action(self, state):
        state_key = self.get_state_key(state)
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.actions}
        return max(self.q_table[state_key], key=self.q_table[state_key].get)

    def choose_action(self, state):
        state_key = self.get_state_key(state)
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.actions}

        if random.random() < self.epsilon:
            return random.choice(self.actions)
        else:
            return self.get_best_action(state)

    def learn(self, current_state, action, reward, next_state):
        current_key = self.get_state_key(current_state)
        next_key = self.get_state_key(next_state)

        if next_key not in self.q_table:
            self.q_table[next_key] = {a: 0.0 for a in self.actions}
        if current_key not in self.q_table:
            self.q_table[current_key] = {a: 0.0 for a in self.actions}

        old_value = self.q_table[current_key][action]
        future_max = max(self.q_table[next_key].values())

        new_value = (1 - self.learning_rate) * old_value + \
                    self.learning_rate * (reward + self.discount * future_max)
        self.q_table[current_key][action] = new_value

    def train(self, episodes=20000, max_steps=200000):
        print(f"[ZeroCool] Starting training for {episodes} episodes...")
        for episode in range(episodes):
            state = (0, 0)
            done = False
            steps = 0

            while not done and steps < max_steps:
                action = self.choose_action(state)
                new_state = self.env.move(state, action)
                reward = self.env.get_reward(new_state)

                self.learn(state, action, reward, new_state)

                state = new_state
                steps += 1

                if state == self.env.goal:
                    done = True

            self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)

            if (episode + 1) % 100 == 0 or episode == 0:
                print(f"[ZeroCool] Episode {episode+1}/{episodes} finished. Steps: {steps}. Epsilon: {self.epsilon:.3f}")

        self.save_q_table()
        print("[ZeroCool] Training complete and Q-table saved.\n")

    def get_action_at(self, position):
        state_key = self.get_state_key(position)
        if state_key in self.q_table:
            return self.get_best_action(position)
        else:
            return None

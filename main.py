from environment import Environment
from agent import Agent
from chat import chat_with_zerocool
from utils import log_diary
from monitor import SystemMonitor

# 🔐 Add these imports for security sim
from security_env import SecurityEnvironment
from security_agent import SecurityAgent

def autonomous_run(agent, env, episodes=5000, max_steps=20000):
    print("[ZeroCool] Starting autonomous simulation...")
    for ep in range(episodes):
        state = (0, 0)
        done = False
        steps = 0
        while not done and steps < max_steps:
            action = agent.choose_action(state)
            new_state = env.move(state, action)
            reward = env.get_reward(new_state)
            agent.learn(state, action, reward, new_state)
            state = new_state
            steps += 1
            if state == env.goal:
                done = True
        agent.epsilon = max(agent.min_epsilon, agent.epsilon * agent.epsilon_decay)
        if (ep+1) % 50 == 0 or ep == 0:
            print(f"[ZeroCool] Episode {ep+1}/{episodes} done. Steps: {steps}, Epsilon: {agent.epsilon:.3f}")
    agent.save_q_table()
    print("[ZeroCool] Autonomous simulation complete and Q-table saved.")
    log_diary(f"Autonomous simulation run: {episodes} episodes completed.")

# 🔐 NEW: Security simulation runner
def run_security_simulation():
    env = SecurityEnvironment()
    agent = SecurityAgent(env)
    log_diary("ZeroCool security simulation started.")

    episodes = 1500
    max_steps = 3000

    for ep in range(episodes):
        state = (0, 0)
        for step in range(max_steps):
            state, _ = agent.step(state)
        agent.epsilon = max(agent.min_epsilon, agent.epsilon * agent.epsilon_decay)
        if (ep + 1) % 10 == 0:
            print(f"[Security Sim] Episode {ep+1}/{episodes} complete. Epsilon: {agent.epsilon:.3f}")

    agent.save_q_table()
    log_diary("Security simulation complete. Learning saved.")

def main_menu():
    # Initialize environment and agent once
    env = Environment(width=500, height=500, num_walls=200)
    agent = Agent(env)
    log_diary("Started new session.")

    while True:
        print("\n[ZeroCool] Choose an option:")
        print("1. Ask ZeroCool what it would do at a position")
        print("2. Let ZeroCool run autonomously")
        print("3. Exit")
        print("4. Talk to ZeroCool (chat + online search)")
        print("5. Run ZeroCool in Security Simulation Mode")
        print("6. Run ZeroCool in Monitor Mode")

        choice = input("Enter choice (1-5): ").strip()

        if choice == "1":
            pos_input = input("Enter position as x,y (e.g. 10,15): ").strip()
            try:
                x, y = map(int, pos_input.split(","))
                pos = (x, y)
                action = agent.get_action_at(pos)
                if action:
                    print(f"[ZeroCool] At position {pos}, I would do: {action}")
                else:
                    print(f"[ZeroCool] I don't have information for position {pos}.")
            except Exception:
                print("Invalid position input.")
        elif choice == "2":
            autonomous_run(agent, env, episodes=5000, max_steps=200000)
        elif choice == "3":
            print("Goodbye!")
            break
        elif choice == "4":
            chat_with_zerocool(agent)
        elif choice == "5":
            run_security_simulation() 
        elif choice == "6":
            monitor = SystemMonitor()
            monitor.monitor_loop()
        else:
            print("Invalid choice, please enter 1-5.")

if __name__ == "__main__":
    main_menu()

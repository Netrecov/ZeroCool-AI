from search import zerocool_learn_from_search

def chat_with_zerocool(agent):
    print("\n[ZeroCool Chat] Type your message. Type 'exit' to quit chat.")
    print("You can ask 'what do you want?' or type 'search: your query' to let ZeroCool learn online.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == 'exit':
            print("[ZeroCool Chat] Goodbye!")
            break

        if user_input.lower().startswith("search:"):
            query = user_input[7:].strip()
            if query:
                zerocool_learn_from_search(query)
                print(f"[ZeroCool] I've learned new information about '{query}'.")
            else:
                print("[ZeroCool] Please provide a search query after 'search:'.")
            continue

        user_lower = user_input.lower()
        if "what do you want" in user_lower:
            print("[ZeroCool] I want to reach the goal in my grid world. That's my purpose.")
        elif "who are you" in user_lower:
            print("[ZeroCool] I am ZeroCool, your friendly grid-learning AI agent.")
        elif "how do you learn" in user_lower:
            print("[ZeroCool] I learn by trying actions and remembering which moves bring me closer to the goal.")
        else:
            print("[ZeroCool] Sorry, I don't understand that yet.")

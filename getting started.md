🚀 Getting Started
🔧 Requirements

Make sure Python 3.8 or newer is installed.

Install dependencies:

pip install psutil numpy requests beautifulsoup4

▶️ Running ZeroCool

From inside the project folder:

python main.py


You’ll see a menu like this:

[ZeroCool] Choose an option:
1. Ask ZeroCool what it would do at a position
2. Let ZeroCool run autonomously
3. Exit
4. Talk to ZeroCool (chat + online search)
5. Run ZeroCool in Security Simulation Mode


Menu Breakdown

Option	Description
1	View ZeroCool’s decision at a given position (from simulation grid).
2	Start autonomous learning runs using the Q-learning environment.
3	Exit ZeroCool safely.
4	Open chat mode — talk, ask questions, or request reports.
5	Launch the security simulation (ZeroCool learns about system threats).
💾 Data & Logs

ZeroCool stores learning data in:

data/q_table.json — Q-learning model

data/memory.json — structured system memory

data/logs/ — ZeroCool’s diary logs and event notes

All learning and curiosity states persist across sessions.

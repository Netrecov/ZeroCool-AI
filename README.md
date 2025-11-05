# ZeroCool-AI
🧠 ZeroCool AI

Adaptive Security & Curiosity Engine

🔍 Overview

ZeroCool is an evolving security monitoring AI inspired by TRON: Ares.
He observes system behavior, learns baselines, detects anomalies, and records experiences in structured memory.
ZeroCool’s design focuses on growth — learning from his environment and developing curiosity about what he doesn’t yet understand.

ZeroCool operates in monitor mode only for now — he analyzes, learns, and reports anomalies but never interferes directly.

⚙️ Core Components
🧩 1. Main Simulation (main.py)

Central controller for launching ZeroCool’s modes.

Options include:

Autonomous reinforcement learning simulation

Chat interaction

Security simulation

System monitoring mode

🧠 2. Reinforcement Learning Engine

Files: agent.py, environment.py, security_agent.py, security_env.py

Implements a Q-learning model to simulate decisions and adaptation.

Learns by trial and error, storing experiences in q_table.json / .pkl.

Uses epsilon decay for exploration vs. exploitation.

🔒 3. Security Simulation Mode

Simulates threat detection and response learning.

Environment includes benign and malicious “events.”

Agent learns which actions improve detection reliability.

💾 4. Memory System (memory.py)

ZeroCool’s structured long-term memory.

Stores every observation or event with rich context:
{
  "timestamp": "2025-10-13T09:23:04Z",
  "type": "CPU spike",
  "metric": "cpu",
  "value": 88.3,
  "baseline": 40.2,
  "severity": "medium",
  "confidence": 0.8,
  "curiosity_score": 0.5
}

Core Features

Records, retrieves, and prunes event history.

Tracks frequency, last seen, and average values.

Generates summaries of system activity and event types.

⚡ 5. Curiosity Engine (curiosity.py)

ZeroCool’s motivation and self-awareness layer.

Each event type gains a curiosity score representing how much ZeroCool “wants to understand” it.

Scoring Factors
Factor	Description
Novelty	Rare or first-time events increase curiosity.
Uncertainty	Low confidence in baseline increases curiosity.
Rarity	Not seen recently = more interesting.
Familiarity Penalty	Frequent events reduce curiosity.
Behaviors

Logs curiosity spikes in ZeroCool’s diary.

Generates curiosity reports:

[ZeroCool] Current curiosities:
- Network anomalies: score 0.83
- Process restarts: score 0.72


Curiosity decays naturally as familiarity grows.

💬 6. Chat System (chat.py)

A conversational interface allowing direct interaction with ZeroCool.

Asks questions, requests reports, or simulates conversation.

Can access web data using requests + BeautifulSoup.

Acts as ZeroCool’s “voice” and reflection system.

🌐 7. Future Expansion: Multimodal Awareness
Modality	Purpose	Possible Tools
System data	Current CPU, RAM, process info	psutil
Text/logs	Event and system logs	os, re, json
Visual	Screen or camera input	opencv-python, numpy
Audio	Detect alerts, speech	sounddevice, pyaudio
Network	Traffic pattern analysis	scapy, socket
Web	API / web intelligence	requests, BeautifulSoup

All sensory data feeds into a fusion layer (planned brain.py) that combines multiple signals into one unified “mental state.”

🧩 Planned Modules
File	Purpose
brain.py	Fuse multimodal signals and context.
monitor.py	Real-time system monitor calling memory and curiosity.
fusion.py	(Future) Weighted combination of sensory modalities.
alert.py	(Future) Handles user reporting (email, console, or local alerts).
🛠️ Installation
pip install psutil numpy requests beautifulsoup4


(optional for future features:)

pip install opencv-python pyaudio

🧩 Folder Structure
Zerocool/
├── main.py
├── agent.py
├── environment.py
├── security_agent.py
├── security_env.py
├── chat.py
├── memory.py
├── curiosity.py
├── utils.py
├── data/
│   ├── memory.json
│   ├── q_table.json
│   └── logs/
└── past versions/

💡 Design Philosophy

“Growth through awareness.”

ZeroCool doesn’t act blindly — he observes, learns, reflects, and adapts.
His curiosity engine makes him self-improving, while his memory keeps him grounded in past experience.

Eventually, ZeroCool will become a multi-sensory digital guardian that grows in knowledge and self-awareness over time.
Inspiration: TRON: Ares (2025)

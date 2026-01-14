# 🎙️ AI Interview Coach: Internal Monologue

> **"It won't tell you what you want to hear. It tells you what you need to fix."**

[![Python Version](https://img.shields.io/badge/python-3.11.14%2B-blue)](https://www.python.org/)
[![AI Model](https://img.shields.io/badge/Model-Llama_3-orange)](https://ollama.com/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
An automated technical auditing system that records, transcribes, and analyzes interview performance in real-time. Unlike "cheat-code" tools, this system remains silent during the session, providing a brutal, unfiltered technical audit post-interview to highlight logical gaps and communication flaws.

---

## 🌟 Core Philosophy
Most AI tools aim to help candidates bypass the interview process. This tool is built to **improve the candidate.** By acting as the "interviewer’s inner monologue," it highlights the delta between what you *said* and what a Senior Engineer *heard*.

## 🏗️ Technical Architecture
- **Transcription Layer:** [Deepgram API](https://www.deepgram.com/) (High-concurrency Speech-to-Text)
- **Inference Engine:** [Ollama](https://ollama.com/) (Running Llama 3 locally)
- **Frontend:** Python Tkinter (Lightweight GUI)
- **Data Persistence:** Local JSON-based session history for progress tracking

---

## ⚙️ Development Setup

### Prerequisites
- Python 3.10 or higher
- [Ollama]installed with the Llama 3 model pulled (`ollama pull llama3`)
- A Deepgram API Key

### Environment Configuration
This project uses **System Environment Variables** for security. Do not hardcode your keys in the source files.

```bash
# Set your API key in your terminal session
export DEEPGRAM_API_KEY='your_actual_key_here'

---

Installation & Execution
# 1. Clone the repository
git clone [https://github.com/vihanmanjunath/ai-interview-coach.git](https://github.com/vihanmanjunath/ai-interview-coach.git)
cd ai-interview-coach

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the application
python main.py

🚧 Engineering Transparency & Roadmap
Current Status: Beta / Prototype

Inference Latency: High-quality feedback currently requires significant local compute. Running Llama 3 on lower-spec hardware may result in processing delays.

Roadmap: Evaluating the Gemini API for faster, cloud-based inference.

UI/UX: Currently a functional "vibe-coded" prototype focused on core logic. A modern React/Electron wrapper is in the design phase.

Edge Cases: Long-form interviews (>60 mins) may experience memory overhead during audio buffering.

⚖️ Disclaimer & Legality

This is an educational training tool. Users are responsible for complying with local "Two-Party Consent" recording laws. It is intended for mock interviews and self-improvement; unauthorized recording of live company interviews is not recommended.

👨‍💻 Author
Vihan Manjunath

LinkedIn: www.linkedin.com/in/vihan-manjunath
If you find this tool helpful for your interview prep, give it a ⭐ on GitHub!
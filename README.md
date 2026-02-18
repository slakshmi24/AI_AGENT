# AI_AGENT# 🤖 Universal Intelligent PR Assistant (AI_Agent)

An autonomous, local AI agent designed to fetch GitHub Pull Request details, analyze failing CI/CD tests, refactor code, and verify fixes locally using the **Model Context Protocol (MCP)** and **Ollama**.

## 🚀 Overview
This agent acts as a "Self-Healing" engineer. It bridges the gap between local code execution and cloud-based repository data to automate the debugging and refactoring process.

- **Discover:** Automatically identify failing tests and error logs in any GitHub PR.
- **Reason:** Analyze git diffs and raw traceback logs using Llama 3.2.
- **Act:** Create local git branches and apply code fixes directly to your local disk.
- **Verify:** Run `pytest` locally to ensure the generated fix actually works before committing.

## 🛠️ Tech Stack
- **AI Brain:** Llama 3.2 (via [Ollama](https://ollama.com/))
- **Protocol:** [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- **Infrastructure:** Python 3.13, FastMCP, PyGithub
- **Local Dev:** GitHub REST API, Subprocess, Git

---

## 📥 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/slakshmi24/AI_Agent.git
cd AI-Agent
```

### 2. Set up a Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Ollama & Model
Download Ollama from [ollama.com](https://ollama.com) and run:

```bash
ollama run llama3.2
```

## 🔑 Authentication
The agent requires a GitHub Personal Access Token (PAT) to read PR details and provide higher API rate limits.

```bash
export GITHUB_TOKEN="your_github_pat_here"
```

## 🖥️ Usage

### 1. Start the MCP Server
This runs the tool-calling backend that interacts with GitHub and your local files.

```bash
python server.py
```

### 2. Run the Agent
In a separate terminal window (with your venv active), launch the interactive loop:

```bash
python client_agent_local.py
```

### 3. Example Prompt
```
"Analyze PR #1 in slakshmi24/AI-Agent. Create a branch 'fix-auth', apply the code fixes, and run local tests to verify."
```

## 📂 Project Structure
- **server.py:** The MCP server housing tools for GitHub API integration, File I/O, and Git management.
- **client_agent_local.py:** The autonomous agent loop that handles Llama 3.2 orchestration and tool execution.
- **requirements.txt:** List of Python dependencies required to run the agent.
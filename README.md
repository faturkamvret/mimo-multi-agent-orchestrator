# MiMo Multi-Agent Orchestrator

> 🤖 Paperclip-style multi-agent control plane powered by Xiaomi MiMo v2.5

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![MiMo](https://img.shields.io/badge/MiMo-v2.5-orange)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Prototype-yellow)

## Overview

A multi-agent orchestration system that coordinates multiple AI agents to solve complex tasks autonomously. Inspired by the "paperclip maximizer" concept but safely applied to practical automation — agents collaborate, delegate, and self-organize to complete multi-step workflows.

**Key capabilities:**
- Dynamic agent spawning and lifecycle management
- Task decomposition with dependency resolution
- Inter-agent messaging and consensus protocols
- Real-time monitoring dashboard
- MiMo v2.5 long-chain reasoning for complex planning

## Architecture

```
┌─────────────────────────────────────────────────┐
│                 ORCHESTRATOR                      │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐   │
│  │  Planner   │  │  Router   │  │  Monitor   │   │
│  │  (MiMo)   │  │  Agent    │  │  Agent     │   │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘   │
│        │               │              │          │
│  ┌─────▼───────────────▼──────────────▼─────┐   │
│  │          Agent Message Bus               │   │
│  └─────┬───────────┬───────────┬────────────┘   │
│        │           │           │                  │
│  ┌─────▼──┐  ┌─────▼──┐  ┌───▼────┐            │
│  │Worker-1│  │Worker-2│  │Worker-N│             │
│  │(MiMo)  │  │(MiMo)  │  │(MiMo)  │            │
│  └────────┘  └────────┘  └────────┘            │
└─────────────────────────────────────────────────┘
         │
    ┌────▼────┐
    │ MiMo    │
    │ v2.5    │
    │  API    │
    └─────────┘
```

## Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/mimo-multi-agent-orchestrator.git
cd mimo-multi-agent-orchestrator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Set your MiMo API key (optional — runs with mock if not set)
export MIMO_API_KEY="your-api-key-here"

# Run the orchestrator
python main.py
```

## Usage

```python
from orchestrator import Orchestrator, Agent

# Initialize the orchestrator
orch = Orchestrator()

# Register agents
orch.register_agent(Agent(role="researcher", capabilities=["search", "analysis"]))
orch.register_agent(Agent(role="coder", capabilities=["python", "docker"]))
orch.register_agent(Agent(role="reviewer", capabilities=["review", "testing"]))

# Submit a complex task
result = orch.execute("Build a Python web scraper and write tests for it")

print(f"Task completed: {result.status}")
print(f"Steps taken: {result.steps}")
print(f"Output: {result.output}")
```

## Demo

Run the included demo:

```bash
python main.py --demo
```

Expected output:

```
[Orchestrator] Initializing multi-agent system...
[Planner] Decomposing task into 4 subtasks...
[Router] Assigning subtasks to agents...
[Worker-1] Starting: Research target websites
[Worker-1] ✅ Research complete
[Worker-2] Starting: Write scraper code
[Worker-3] Starting: Write test suite
[Worker-2] ✅ Scraper written
[Worker-3] ✅ Tests written
[Monitor] All subtasks complete. Merging results.
[Orchestrator] Task completed in 4.2s
```

## Screenshots

<!-- Add screenshots here -->
<!-- ![Demo](demo/screenshot.png) -->

## How It Works

1. **Task Decomposition** — MiMo v2.5 breaks complex tasks into directed acyclic graph (DAG) of subtasks
2. **Agent Matching** — Router selects optimal agents based on capability matching
3. **Parallel Execution** — Independent subtasks run concurrently
4. **Consensus** — Agents validate each other's outputs
5. **Aggregation** — Results merged into final deliverable

## Roadmap

- [ ] Web UI dashboard for real-time monitoring
- [ ] Persistent agent memory across sessions
- [ ] Plugin system for custom agent capabilities
- [ ] Integration with external tools (GitHub, Slack, etc.)

## License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built with [Xiaomi MiMo v2.5](https://github.com/XiaomiMiMo) — Long-chain reasoning for AI agents.*

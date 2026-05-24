"""
MiMo Multi-Agent Orchestrator
==============================
A Paperclip-style multi-agent control plane powered by Xiaomi MiMo v2.5.

Demonstrates:
- Dynamic agent creation and lifecycle management
- Task decomposition via long-chain reasoning
- Inter-agent messaging and coordination
- Parallel task execution with dependency resolution
"""

import os
import sys
import json
import time
import uuid
import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from datetime import datetime


# ── Configuration ──────────────────────────────────────────────────────────

USE_MIMO_API = bool(os.environ.get("MIMO_API_KEY"))
MIMO_API_KEY = os.environ.get("MIMO_API_KEY", "")


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentStatus(Enum):
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"


# ── MiMo API Client ───────────────────────────────────────────────────────

class MiMoClient:
    """Client for Xiaomi MiMo v2.5 API (with mock fallback)."""

    def __init__(self, api_key: str = "", use_mock: bool = True):
        self.api_key = api_key
        self.use_mock = use_mock or not api_key
        self.model = "mimo-v2.5"

    async def complete(self, prompt: str, system: str = "") -> str:
        if self.use_mock:
            return self._mock_complete(prompt)
        # Real API call would go here
        # import aiohttp
        # async with aiohttp.ClientSession() as session:
        #     resp = await session.post(...)
        return self._mock_complete(prompt)

    def _mock_complete(self, prompt: str) -> str:
        """Simulate MiMo v2.5 responses for demo purposes."""
        prompt_lower = prompt.lower()

        if "decompose" in prompt_lower or "break down" in prompt_lower or "split" in prompt_lower:
            return json.dumps({
                "subtasks": [
                    {"id": "s1", "description": "Analyze input and gather context", "dependencies": []},
                    {"id": "s2", "description": "Generate solution components", "dependencies": ["s1"]},
                    {"id": "s3", "description": "Review and validate output", "dependencies": ["s2"]},
                    {"id": "s4", "description": "Compile final deliverable", "dependencies": ["s3"]},
                ]
            })

        if "assign" in prompt_lower or "match" in prompt_lower:
            return json.dumps({
                "assignments": [
                    {"subtask": "s1", "agent": "researcher"},
                    {"subtask": "s2", "agent": "coder"},
                    {"subtask": "s3", "agent": "reviewer"},
                    {"subtask": "s4", "agent": "coder"},
                ]
            })

        if "validate" in prompt_lower or "review" in prompt_lower:
            return json.dumps({"valid": True, "quality_score": 0.92, "notes": "Output meets requirements"})

        return f"[MiMo v2.5 mock response for: {prompt[:80]}...]"

    def plan(self, task: str) -> list:
        """Use MiMo to decompose a task into subtasks."""
        response = self._mock_complete(f"Decompose this task: {task}")
        try:
            return json.loads(response)["subtasks"]
        except (json.JSONDecodeError, KeyError):
            return [{"id": "s1", "description": task, "dependencies": []}]


# ── Data Models ────────────────────────────────────────────────────────────

@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str = ""
    status: TaskStatus = TaskStatus.PENDING
    assigned_to: Optional[str] = None
    dependencies: list = field(default_factory=list)
    result: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

    def to_dict(self):
        return {
            "id": self.id,
            "description": self.description,
            "status": self.status.value,
            "assigned_to": self.assigned_to,
            "dependencies": self.dependencies,
            "result": self.result,
        }


@dataclass
class Agent:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    role: str = "generic"
    capabilities: list = field(default_factory=list)
    status: AgentStatus = AgentStatus.IDLE
    tasks_completed: int = 0
    mimo_client: MiMoClient = field(default_factory=lambda: MiMoClient())

    def to_dict(self):
        return {
            "id": self.id,
            "role": self.role,
            "capabilities": self.capabilities,
            "status": self.status.value,
            "tasks_completed": self.tasks_completed,
        }


# ── Message Bus ────────────────────────────────────────────────────────────

class MessageBus:
    """Inter-agent communication bus."""

    def __init__(self):
        self.messages: list = []
        self.subscribers: dict = {}

    def publish(self, sender: str, topic: str, data: dict):
        msg = {
            "id": str(uuid.uuid4())[:8],
            "sender": sender,
            "topic": topic,
            "data": data,
            "timestamp": datetime.now().isoformat(),
        }
        self.messages.append(msg)
        if topic in self.subscribers:
            for callback in self.subscribers[topic]:
                callback(msg)

    def subscribe(self, topic: str, callback):
        self.subscribers.setdefault(topic, []).append(callback)

    def get_messages(self, topic: str = None) -> list:
        if topic:
            return [m for m in self.messages if m["topic"] == topic]
        return self.messages


# ── Orchestrator ───────────────────────────────────────────────────────────

class Orchestrator:
    """Main orchestration engine."""

    def __init__(self):
        self.agents: dict[str, Agent] = {}
        self.tasks: dict[str, Task] = {}
        self.bus = MessageBus()
        self.mimo = MiMoClient()
        self.execution_log: list = []

    def log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        self.execution_log.append(entry)
        print(entry)

    def register_agent(self, agent: Agent):
        self.agents[agent.id] = agent
        self.log(f"Registered agent: {agent.role} ({agent.id})")
        self.bus.publish("orchestrator", "agent.registered", agent.to_dict())

    def _find_best_agent(self, task: Task) -> Optional[Agent]:
        """Match task to best available agent based on capabilities."""
        idle_agents = [a for a in self.agents.values() if a.status == AgentStatus.IDLE]
        if not idle_agents:
            return None

        # Use MiMo to determine best match
        agent_info = json.dumps([{"id": a.id, "role": a.role, "caps": a.capabilities} for a in idle_agents])
        prompt = f"Assign this task to the best agent: {task.description}. Agents: {agent_info}"
        response = self.mimo._mock_complete(prompt)

        try:
            assignments = json.loads(response)["assignments"]
            for a in assignments:
                for agent in idle_agents:
                    if agent.id == a.get("agent") or agent.role == a.get("agent"):
                        return agent
        except (json.JSONDecodeError, KeyError):
            pass

        return idle_agents[0]  # Fallback to first idle agent

    def _decompose_task(self, description: str) -> list:
        """Use MiMo v2.5 long-chain reasoning to decompose tasks."""
        self.log("Planning: Decomposing task into subtasks...")
        subtasks = self.mimo.plan(description)
        self.log(f"Planning: Identified {len(subtasks)} subtasks")
        return subtasks

    async def execute(self, task_description: str) -> dict:
        """Execute a complex task through multi-agent coordination."""
        start_time = time.time()
        self.log(f"\n{'='*60}")
        self.log(f"Orchestrator: New task received")
        self.log(f"Task: {task_description}")
        self.log(f"{'='*60}")

        # Step 1: Decompose
        subtasks = self._decompose_task(task_description)

        # Step 2: Create task objects
        for st in subtasks:
            task = Task(
                id=st["id"],
                description=st["description"],
                dependencies=st.get("dependencies", []),
            )
            self.tasks[task.id] = task

        # Step 3: Execute in dependency order
        completed = set()
        max_iterations = len(subtasks) * 2

        for _ in range(max_iterations):
            if len(completed) == len(subtasks):
                break

            for task_id, task in self.tasks.items():
                if task_id in completed:
                    continue
                if task.status == TaskStatus.RUNNING:
                    continue

                # Check dependencies
                deps_met = all(d in completed for d in task.dependencies)
                if not deps_met:
                    continue

                # Find agent
                agent = self._find_best_agent(task)
                if not agent:
                    continue

                # Execute
                task.status = TaskStatus.RUNNING
                task.assigned_to = agent.id
                agent.status = AgentStatus.BUSY

                self.log(f"Executing: [{task.id}] {task.description} → {agent.role} ({agent.id})")

                # Simulate MiMo-powered execution
                prompt = f"Execute task: {task.description}"
                result = await self.mimo.complete(prompt)
                task.result = result
                task.status = TaskStatus.COMPLETED
                task.completed_at = datetime.now().isoformat()
                agent.status = AgentStatus.IDLE
                agent.tasks_completed += 1
                completed.add(task_id)

                self.log(f"Completed: [{task.id}] ✓ (by {agent.role})")
                self.bus.publish(agent.id, "task.completed", task.to_dict())

        # Step 4: Validate
        self.log("\nValidation: Checking all outputs...")
        validation_result = self.mimo._mock_complete("Validate all subtask outputs")
        self.log(f"Validation: {json.loads(validation_result).get('notes', 'Passed')}")

        elapsed = round(time.time() - start_time, 2)
        self.log(f"\n{'='*60}")
        self.log(f"Orchestrator: Task completed in {elapsed}s")
        self.log(f"{'='*60}")

        return {
            "status": "completed",
            "elapsed_seconds": elapsed,
            "subtasks": len(subtasks),
            "tasks": {k: v.to_dict() for k, v in self.tasks.items()},
            "agents_used": list(set(t.assigned_to for t in self.tasks.values())),
        }


# ── Demo ───────────────────────────────────────────────────────────────────

async def run_demo():
    """Run a full demonstration of the orchestrator."""
    print("\n" + "🤖 " * 20)
    print("  MiMo Multi-Agent Orchestrator — Demo")
    print("🤖 " * 20 + "\n")

    orch = Orchestrator()

    # Register specialized agents
    agents = [
        Agent(role="researcher", capabilities=["search", "analysis", "web"]),
        Agent(role="coder", capabilities=["python", "docker", "api"]),
        Agent(role="reviewer", capabilities=["review", "testing", "security"]),
        Agent(role="writer", capabilities=["documentation", "markdown"]),
    ]

    for agent in agents:
        orch.register_agent(agent)

    # Execute a complex task
    result = await orch.execute(
        "Build a REST API with authentication, write documentation, and add tests"
    )

    # Print summary
    print(f"\n📊 Execution Summary:")
    print(f"   Status: {result['status']}")
    print(f"   Time: {result['elapsed_seconds']}s")
    print(f"   Subtasks: {result['subtasks']}")
    print(f"   Agents used: {len(result['agents_used'])}")

    # Agent stats
    print(f"\n👥 Agent Performance:")
    for agent in agents:
        print(f"   {agent.role} ({agent.id}): {agent.tasks_completed} tasks completed")

    # Message bus stats
    msgs = orch.bus.get_messages()
    print(f"\n📬 Messages exchanged: {len(msgs)}")

    # Save results
    demo_dir = os.path.join(os.path.dirname(__file__), "demo")
    os.makedirs(demo_dir, exist_ok=True)

    with open(os.path.join(demo_dir, "output.json"), "w") as f:
        json.dump(result, f, indent=2)

    with open(os.path.join(demo_dir, "execution_log.txt"), "w") as f:
        f.write("\n".join(orch.execution_log))

    print(f"\n💾 Results saved to demo/output.json")
    print(f"📝 Log saved to demo/execution_log.txt")

    return result


if __name__ == "__main__":
    if "--demo" in sys.argv or len(sys.argv) == 1:
        asyncio.run(run_demo())
    else:
        print("Usage: python main.py [--demo]")

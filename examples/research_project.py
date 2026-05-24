# Example: Multi-Agent Task Execution
from orchestrator import Orchestrator, Agent, MiMoClient

async def example_research_project():
    """Example: Coordinate agents to research a topic."""
    orch = Orchestrator()

    # Register agents with specific skills
    orch.register_agent(Agent(role="web-researcher", capabilities=["search", "crawling"]))
    orch.register_agent(Agent(role="data-analyst", capabilities=["statistics", "visualization"]))
    orch.register_agent(Agent(role="report-writer", capabilities=["writing", "formatting"]))

    result = await orch.execute(
        "Research the impact of AI on healthcare and produce a 1-page summary"
    )

    print(f"Result: {json.dumps(result, indent=2)}")

if __name__ == "__main__":
    import asyncio, json
    asyncio.run(example_research_project())

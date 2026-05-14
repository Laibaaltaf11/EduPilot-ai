import logging
# pyrefly: ignore [missing-import]
from crewai import Crew, Process
from backend.agents.base_agent import BaseAgentFactory
from backend.utils.logger import setup_logger

logger = setup_logger("orchestrator")

class EduPilotOrchestrator:
    def __init__(self):
        self.agent_factory = BaseAgentFactory()
        logger.info("[✓] CrewAI Initialized")

    def run_hierarchical_workflow(self, task_description: str):
        """Runs a Hybrid Hierarchical + Sequential workflow."""
        try:
            # Create Agents
            manager_agent = self.agent_factory.create_agent(
                role="Educational Task Manager",
                goal="Oversee the educational workflow and delegate tasks.",
                backstory="An experienced AI orchestrator that manages complex educational processes."
            )

            research_agent = self.agent_factory.create_agent(
                role="Content Researcher",
                goal="Research and extract core educational concepts.",
                backstory="Expert at parsing documents and extracting key academic concepts."
            )

            formatter_agent = self.agent_factory.create_agent(
                role="JSON Output Formatter",
                goal="Format the final result into strict JSON format.",
                backstory="A meticulous agent that only produces valid JSON outputs.",
                allow_delegation=False
            )

            # Define Tasks (To be bound to agents via Crew)
            from crewai import Task

            research_task = Task(
                description=f"Research the following topic: {task_description}",
                expected_output="Detailed research findings.",
                agent=research_agent
            )

            formatting_task = Task(
                description="Take the research findings and convert them into a structured JSON with 'title', 'summary', and 'key_points' (list) fields. Output STRICT RAW JSON ONLY.",
                expected_output="A raw JSON string.",
                agent=formatter_agent
            )

            # Create Crew with Hierarchical process
            crew = Crew(
                agents=[manager_agent, research_agent, formatter_agent],
                tasks=[research_task, formatting_task],
                process=Process.hierarchical,
                manager_llm=self.agent_factory.llm,
                verbose=2
            )

            logger.info("Starting workflow execution...")
            # Execute with retry
            result = self.agent_factory.execute_with_retry(crew.kickoff)
            logger.info("Workflow execution completed.")
            return result

        except Exception as e:
            logger.error(f"Orchestration failed: {e}")
            raise

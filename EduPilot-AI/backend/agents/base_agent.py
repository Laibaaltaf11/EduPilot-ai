from langchain_google_genai import ChatGoogleGenerativeAI
from crewai import Agent
from tenacity import retry, stop_after_attempt, wait_exponential
from backend.config.settings import settings
from backend.utils.logger import setup_logger

logger = setup_logger("base_agent")

class BaseAgentFactory:
    def __init__(self):
        # Ensure we use Gemini API for agents
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-1.5-pro-latest",
                verbose=True,
                temperature=0.2,
                google_api_key=settings.GEMINI_API_KEY
            )
            logger.info("[✓] gemini api initialized for agents")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {e}")
            raise

    def create_agent(self, role: str, goal: str, backstory: str, tools=None) -> Agent:
        """Create a standard agent with JSON response enforcement."""
        
        # Enforce STRICT RAW JSON output instruction
        backstory_with_json_rule = (
            f"{backstory}\n\n"
            "CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY. "
            "Do not include markdown formatting like ```json or ```. "
            "Do not include conversational text before or after the JSON."
        )

        agent = Agent(
            role=role,
            goal=goal,
            backstory=backstory_with_json_rule,
            verbose=True,
            allow_delegation=True, # Supports Hierarchical structures
            llm=self.llm,
            tools=tools if tools else []
        )
        logger.info(f"Agent created: {role}")
        return agent

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def execute_with_retry(self, func, *args, **kwargs):
        """Execute agent/crew operations with retry and exception handling."""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Execution failed, retrying... Error: {e}")
            raise

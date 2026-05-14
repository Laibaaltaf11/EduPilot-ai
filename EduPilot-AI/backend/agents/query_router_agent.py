import json
from pydantic import BaseModel, Field
from typing import Literal
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("query_router_agent")

# Define the strict Pydantic output schema
class IntentSchema(BaseModel):
    intent: Literal["study", "career", "interview"] = Field(
        ..., description="The classified intent of the user's query."
    )
    confidence: float = Field(
        ..., description="Confidence score of the classification between 0.0 and 1.0."
    )
    next_pipeline: str = Field(
        ..., description="The name of the next pipeline to trigger based on the intent."
    )

class QueryRouterAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start QueryRouterAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def route_query(self, user_query: str) -> str:
        """
        Classifies the user query into one of three intents: study, career, or interview.
        Returns STRICT RAW JSON ONLY matching the IntentSchema.
        """
        try:
            logger.info(f"Routing user query: '{user_query}'")
            
            prompt = f"""
            You are a highly intelligent intent classification router.
            Analyze the following user query and classify it into exactly one of these intents:
            - "study"
            - "career"
            - "interview"
            
            Based on the classification, determine the appropriate `next_pipeline` to trigger:
            - If intent is "study", next_pipeline should be "academic_rag_pipeline".
            - If intent is "career", next_pipeline should be "career_advising_pipeline".
            - If intent is "interview", next_pipeline should be "interview_prep_pipeline".
            
            Determine your `confidence` score (between 0.0 and 1.0) for this classification.

            User Query: "{user_query}"

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "intent": "study|career|interview",
                "confidence": 0.0,
                "next_pipeline": "pipeline_name"
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation and strict Pydantic validation to the centralized service
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=IntentSchema
            )
            
            logger.info(f"Query routed successfully. Intent: {validated_data['intent']} (Conf: {validated_data['confidence']})")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Agent failed to classify query '{user_query}': {e}")
            raise

query_router = QueryRouterAgent()

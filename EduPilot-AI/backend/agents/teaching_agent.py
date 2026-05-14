import json
from typing import Literal
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("teaching_agent")

# Strict Pydantic output schema
class TeachingSchema(BaseModel):
    answer: str = Field(
        ..., description="The beginner-friendly, educational explanation of the topic."
    )
    summary: str = Field(
        ..., description="A short, concise summary of the answer."
    )
    difficulty_level: Literal["Beginner", "Intermediate", "Advanced"] = Field(
        ..., description="The perceived difficulty level of the concepts explained."
    )

class TeachingAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start TeachingAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def explain_concept(self, query: str, context: str) -> str:
        """
        Takes a user query and the retrieved context chunks, and provides a clear,
        beginner-friendly educational explanation.
        Returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info(f"Generating teaching explanation for query: '{query[:50]}...'")
            
            prompt = f"""
            You are a highly skilled, supportive Teaching Agent.
            Your task is to explain the user's query clearly, relying ONLY on the provided context.
            
            User Query: "{query}"
            
            Retrieved Context:
            {context}
            
            Requirements:
            1. Provide a beginner-friendly explanation ("answer"). Maintain an encouraging, educational tone.
            2. Write a concise "summary" of your answer (1-2 sentences).
            3. Evaluate the complexity of the source material and assign a "difficulty_level" ("Beginner", "Intermediate", or "Advanced").

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this schema:
            {{
                "answer": "Your detailed, beginner-friendly explanation here.",
                "summary": "Short, concise summary here.",
                "difficulty_level": "Beginner|Intermediate|Advanced"
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation and strict Pydantic validation to the centralized service
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=TeachingSchema
            )
            
            logger.info(f"Teaching explanation generated successfully. Evaluated Difficulty: {validated_data['difficulty_level']}")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error generating teaching explanation: {e}")
            raise

teaching_agent = TeachingAgent()

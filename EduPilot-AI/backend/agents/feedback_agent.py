import json
from typing import List, Dict
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("feedback_agent")

# Strict Pydantic output schema
class FeedbackSchema(BaseModel):
    score: int = Field(
        ..., description="An overall interview performance score out of 100."
    )
    strengths: List[str] = Field(
        ..., description="A list of technical and soft skill strengths explicitly demonstrated by the candidate during the interview."
    )
    weaknesses: List[str] = Field(
        ..., description="A list of critical areas where the candidate struggled, missed edge cases, or lacked depth."
    )
    roadmap: List[str] = Field(
        ..., description="A list of actionable steps or learning recommendations to help the candidate improve."
    )

class FeedbackAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start FeedbackAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def generate_feedback(self, transcript: List[Dict[str, str]]) -> str:
        """
        Analyzes the full interview transcript, evaluates the candidate's answers, 
        and generates a final feedback report.
        Returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info("Analyzing full interview transcript to generate final feedback...")
            
            if not transcript:
                raise ValueError("Cannot generate feedback on an empty interview transcript.")
                
            # Serialize the transcript so the LLM can clearly parse the interaction
            transcript_str = json.dumps(transcript, indent=2)
            
            prompt = f"""
            You are an Expert Technical Hiring Manager and Career Coach.
            Your task is to review the following completed interview transcript and generate a comprehensive, highly constructive feedback report for the candidate.
            
            ### Interview Transcript:
            {transcript_str}
            
            Task:
            1. Evaluate the candidate's answers for correctness, technical depth, communication, and problem-solving ability.
            2. Assign an overall objective `score` from 0 to 100.
            3. Extract the candidate's top `strengths` demonstrated during the interaction.
            4. Identify specific `weaknesses`, blind spots, or missed concepts.
            5. Provide a constructive, actionable `roadmap` detailing what they should study or practice next.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "score": 0,
                "strengths": ["Strength 1", "Strength 2"],
                "weaknesses": ["Weakness 1", "Weakness 2"],
                "roadmap": ["Step 1 to improve", "Step 2 to improve"]
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation, markdown stripping, and Pydantic validation
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=FeedbackSchema
            )
            
            logger.info(f"Feedback successfully generated. Candidate Score: {validated_data['score']}/100")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error generating interview feedback: {e}")
            raise

feedback_agent = FeedbackAgent()

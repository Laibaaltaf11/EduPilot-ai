import json
from typing import List, Dict
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("technical_interviewer_agent")

# Strict Pydantic output schema
class TechnicalInterviewSchema(BaseModel):
    evaluation_notes: str = Field(
        ..., description="Private notes evaluating the candidate's previous answer. What did they do well? What did they miss?"
    )
    follow_up: str = Field(
        ..., description="A note indicating if a follow-up is needed based on their answer (e.g., 'Yes, probing on optimization' or 'No, moving on')."
    )
    next_question: str = Field(
        ..., description="The exact text of the next technical or follow-up question to ask the candidate."
    )

class TechnicalInterviewerAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start TechnicalInterviewerAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def conduct_interview_turn(self, interview_plan: str, interview_history: List[Dict[str, str]], latest_candidate_answer: str) -> str:
        """
        Evaluates the candidate's latest answer, dynamically adjusts based on the 
        interview memory, and generates the next adaptive question.
        Returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info("Evaluating candidate answer and determining next interview turn...")
            
            # Format the memory into a readable string for the LLM
            if interview_history:
                history_str = json.dumps(interview_history, indent=2)
            else:
                history_str = "No previous history. This is the start of the interview."
            
            prompt = f"""
            You are an Expert AI Technical Interviewer conducting a live adaptive interview.
            
            ### Master Interview Plan (Target Topics & Difficulty):
            {interview_plan}
            
            ### Interview Memory (Past interactions):
            {history_str}
            
            ### Latest Candidate Answer:
            "{latest_candidate_answer}"
            
            Task:
            1. Evaluate the `latest_candidate_answer` critically. Was it correct? Did it lack depth? Write your internal assessment in `evaluation_notes`. (If this is the start of the interview, simply note that the interview is beginning).
            2. Determine if a `follow_up` question is needed based on their latest answer. If they missed something crucial or answered too vaguely, note that you are probing deeper.
            3. Decide on the `next_question`. If a follow-up is needed, ask the probing question. If they answered perfectly or it's time to move on, pick the next logical topic from the Master Interview Plan and adapt it to their demonstrated skill level.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "evaluation_notes": "Internal evaluation of the answer...",
                "follow_up": "Yes, probing on edge cases... | No, moving to next topic.",
                "next_question": "The actual text of the next question to ask the user."
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation and validation to the central service
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=TechnicalInterviewSchema
            )
            
            logger.info(f"Interview turn processed. Next question generated. Follow-up status: {validated_data['follow_up']}")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error conducting technical interview turn: {e}")
            raise

technical_interviewer = TechnicalInterviewerAgent()

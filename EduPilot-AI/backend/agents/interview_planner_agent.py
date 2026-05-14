import json
from typing import List, Literal
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("interview_planner_agent")

# Strict Pydantic output schema
class InterviewPlanSchema(BaseModel):
    technical_questions: List[str] = Field(
        ..., description="A list of targeted technical questions based on the candidate's skills and the job requirements."
    )
    behavioral_questions: List[str] = Field(
        ..., description="A list of behavioral questions testing culture fit, teamwork, and past experiences."
    )
    difficulty: Literal["Beginner", "Intermediate", "Advanced", "Expert"] = Field(
        ..., description="The adaptive difficulty level of the interview based on the candidate's resume and GitHub data."
    )

class InterviewPlannerAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start InterviewPlannerAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def generate_plan(self, resume_data: str, job_description: str, github_data: str) -> str:
        """
        Synthesizes Resume, Job Description, and GitHub data to generate an adaptive
        interview plan with technical and behavioral questions.
        Returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info("Generating personalized, adaptive interview plan...")
            
            prompt = f"""
            You are an Expert Technical Interviewer and Hiring Manager.
            Your task is to generate a highly personalized interview plan for a candidate based on their background and the target role.
            
            ### Target Job Description:
            {job_description}
            
            ### Candidate Resume Data:
            {resume_data}
            
            ### Candidate GitHub Analysis:
            {github_data}
            
            Task:
            1. Analyze the candidate's true expertise level by cross-referencing their Resume claims with their GitHub output.
            2. Determine an appropriate adaptive `difficulty` ("Beginner", "Intermediate", "Advanced", or "Expert") based on this analysis.
            3. Generate a list of targeted `technical_questions`. Focus on the technologies they use (from GitHub/Resume) that align with the Job Description. Make sure the depth of the questions matches the assigned difficulty.
            4. Generate a list of relevant `behavioral_questions` to assess their soft skills, teamwork, and past project experiences.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "technical_questions": ["Technical Q1", "Technical Q2"],
                "behavioral_questions": ["Behavioral Q1", "Behavioral Q2"],
                "difficulty": "Beginner|Intermediate|Advanced|Expert"
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation and validation to the central service
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=InterviewPlanSchema
            )
            
            logger.info(f"Interview plan generated successfully. Difficulty: {validated_data['difficulty']} | Technical Qs: {len(validated_data['technical_questions'])}")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error generating interview plan: {e}")
            raise

interview_planner = InterviewPlannerAgent()

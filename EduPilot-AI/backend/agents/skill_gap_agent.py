import json
from typing import List
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("skill_gap_agent")

# Strict Pydantic output schema
class SkillGapSchema(BaseModel):
    match_percentage: int = Field(
        ..., description="ATS match score representing the semantic similarity percentage between the resume and job description (0-100)."
    )
    missing_skills: List[str] = Field(
        ..., description="A list of critical skills found in the job description but missing from the resume."
    )
    recommendations: List[str] = Field(
        ..., description="A roadmap or list of actionable recommendations for the candidate to bridge the skill gap."
    )

class SkillGapAgent:
    def __init__(self):
        self.gemini = gemini_service
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start SkillGapAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def analyze_gap(self, resume_data: str, job_description: str) -> str:
        """
        Compares candidate resume data (raw text or parsed JSON) against a target job description.
        Computes semantic ATS scoring, detects gaps, and returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info("Executing semantic ATS scoring and skill gap analysis.")
            
            prompt = f"""
            You are an expert AI Career Advisor and ATS (Applicant Tracking System) Scorer.
            Compare the provided Candidate Resume against the target Job Description.
            
            Candidate Resume Data:
            {resume_data}
            
            Target Job Description:
            {job_description}
            
            Task:
            1. Analyze the semantic similarity between the candidate's experience/skills and the job requirements.
            2. Compute an ATS `match_percentage` (an integer from 0 to 100).
            3. Detect any critical `missing_skills` that are required by the job but absent or poorly represented in the resume.
            4. Provide an actionable roadmap via `recommendations` for the candidate to bridge these gaps.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "match_percentage": 0,
                "missing_skills": ["skill A", "skill B"],
                "recommendations": ["step 1", "step 2"]
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # Delegate generation and strict Pydantic validation to the centralized service
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=SkillGapSchema
            )
            
            logger.info(f"Skill gap analysis complete. ATS Match: {validated_data['match_percentage']}% | Missing Skills Detected: {len(validated_data['missing_skills'])}")
            
            # The agent is required to return RAW JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error performing skill gap analysis: {e}")
            raise

skill_gap_agent = SkillGapAgent()

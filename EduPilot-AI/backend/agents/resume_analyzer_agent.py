import os
import json
from typing import List
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_community.document_loaders import PyPDFLoader

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("resume_analyzer_agent")

# Strict Pydantic output schema
class ResumeSchema(BaseModel):
    skills: List[str] = Field(
        ..., description="A list of technical and soft skills extracted from the resume."
    )
    projects: List[str] = Field(
        ..., description="A list of distinct projects or key portfolio items worked on."
    )
    experience: List[str] = Field(
        ..., description="A list summarizing past work experience, roles, or companies."
    )
    education: List[str] = Field(
        ..., description="A list of educational degrees, schools, or certifications."
    )

class ResumeAnalyzerAgent:
    def __init__(self):
        self.gemini = gemini_service
        self.output_dir = "outputs/resumes"
        
        # Ensure output directory exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start ResumeAnalyzerAgent.")

    def _parse_pdf(self, file_path: str) -> str:
        """Helper to safely extract raw text from a resume PDF."""
        logger.info(f"Parsing resume PDF: {file_path}")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Resume PDF not found: {file_path}")
        
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        # Combine all pages into a single text block
        text = "\n".join([doc.page_content for doc in documents])
        return text

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def analyze_resume(self, file_path: str) -> str:
        """
        Parses a resume PDF, extracts structured info using Gemini,
        saves the output locally, and returns STRICT RAW JSON ONLY.
        """
        try:
            # 1. Parse PDF text
            resume_text = self._parse_pdf(file_path)
            
            # 2. Prompt Gemini for extraction
            prompt = f"""
            You are an expert HR Resume Analyzer Agent.
            Your task is to carefully analyze the following resume text and extract the candidate's skills, projects, experience, and education.
            
            Resume Text:
            {resume_text}
            
            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "skills": ["skill 1", "skill 2"],
                "projects": ["project 1 details", "project 2 details"],
                "experience": ["experience 1 details", "experience 2 details"],
                "education": ["education 1 details", "education 2 details"]
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # 3. Utilize centralized service to enforce validation and generation
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=ResumeSchema
            )
            
            logger.info(f"Resume analyzed successfully. Extracted {len(validated_data['skills'])} skills, {len(validated_data['experience'])} experience entries.")

            # 4. Store parsed outputs locally
            file_name = os.path.basename(file_path)
            output_file = os.path.join(self.output_dir, f"{file_name}_parsed.json")
            
            # Write to disk
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(validated_data, f, indent=4)
                
            logger.info(f"Saved parsed resume JSON successfully to: {output_file}")

            # 5. Return strictly raw JSON
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error analyzing resume {file_path}: {e}")
            raise

resume_analyzer = ResumeAnalyzerAgent()

import json
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential
from pydantic import BaseModel, ValidationError
from typing import Type, Dict, Any, List

from backend.config.settings import settings
from backend.utils.logger import setup_logger

logger = setup_logger("gemini_service")

try:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    logger.info("[INFO] gemini api")
except Exception as e:
    logger.error(f"Failed to configure gemini api: {e}")
    raise

class GeminiService:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-pro-latest')
        self.embedding_model = 'models/embedding-001'

    def _repair_json(self, raw_str: str) -> str:
        """Attempt to automatically repair common malformed JSON issues."""
        clean_str = raw_str.strip()
        if clean_str.startswith("```json"):
            clean_str = clean_str[7:]
        elif clean_str.startswith("```"):
            clean_str = clean_str[3:]
            
        if clean_str.endswith("```"):
            clean_str = clean_str[:-3]
            
        clean_str = clean_str.strip()
        
        # Simple automatic repair for trailing commas or missing braces could go here
        # For now, stripping spaces and markdown handles 99% of LLM JSON errors
        return clean_str

    def validate_json_schema(self, raw_json: str, schema_model: Type[BaseModel] = None) -> Dict[str, Any]:
        """Validates JSON and automatically repairs malformed formatting."""
        repaired_json = self._repair_json(raw_json)
        try:
            parsed_data = json.loads(repaired_json)
            if schema_model:
                validated = schema_model(**parsed_data)
                logger.info("[INFO] JSON response validated")
                return validated.model_dump()
            logger.info("[INFO] JSON response validated")
            return parsed_data
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}. Raw: {repaired_json}")
            raise ValueError(f"Invalid JSON format: {e}")
        except ValidationError as e:
            logger.error(f"JSON validation error: {e}. Parsed: {parsed_data}")
            raise ValueError(f"JSON does not match required schema: {e}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def generate_json_response(self, prompt: str, schema_model: Type[BaseModel] = None, timeout: int = 60) -> Dict[str, Any]:
        """
        Generates a response from Gemini API.
        Includes retry handling, timeout handling, and strict JSON validation.
        """
        try:
            # Enforce JSON output requirement in the prompt
            json_prompt = f"{prompt}\n\nCRITICAL INSTRUCTION: You MUST return strictly valid JSON ONLY."
            
            # Using request_options for timeout handling
            request_options = {"timeout": timeout}
            
            response = self.model.generate_content(
                json_prompt,
                generation_config=genai.types.GenerationConfig(
                    response_mime_type="application/json",
                ),
                request_options=request_options
            )
            
            return self.validate_json_schema(response.text, schema_model)
            
        except Exception as e:
            logger.error(f"Exception during generate_json_response: {e}")
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def generate_embeddings(self, text: str, timeout: int = 30) -> List[float]:
        """
        Generates embeddings for a given text.
        Includes retry handling, timeout handling, and exception handling.
        """
        try:
            result = genai.embed_content(
                model=self.embedding_model,
                content=text,
                task_type="retrieval_document",
                request_options={"timeout": timeout}
            )
            
            return result['embedding']
            
        except Exception as e:
            logger.error(f"Exception during generate_embeddings: {e}")
            raise

gemini_service = GeminiService()

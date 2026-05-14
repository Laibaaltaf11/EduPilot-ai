import json
import re
from typing import Type, Dict, Any, Optional
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.utils.logger import setup_logger

logger = setup_logger("json_validators")

def repair_json(raw_json: str) -> str:
    """
    Attempts to manually repair malformed JSON strings.
    Handles common LLM artifacts like markdown code blocks and trailing commas.
    """
    clean_str = raw_json.strip()
    
    # Strip markdown blocks
    if clean_str.startswith("```json"):
        clean_str = clean_str[7:]
    elif clean_str.startswith("```"):
        clean_str = clean_str[3:]
        
    if clean_str.endswith("```"):
        clean_str = clean_str[:-3]
        
    clean_str = clean_str.strip()
    
    # Attempt to fix trailing commas before closing braces/brackets
    # This regex looks for a comma followed by spaces/newlines and then a } or ]
    clean_str = re.sub(r',\s*([}\]])', r'\1', clean_str)
    
    return clean_str

def validate_schema(parsed_data: Dict[str, Any], schema_model: Type[BaseModel]) -> Dict[str, Any]:
    """
    Validates a parsed JSON dictionary against a strict Pydantic schema.
    Provides precise missing field detection and strict type enforcement.
    """
    try:
        validated_data = schema_model(**parsed_data)
        logger.info(f"Schema validation passed successfully for: {schema_model.__name__}")
        return validated_data.model_dump()
    except ValidationError as e:
        # Explicit missing field detection for debugging
        missing_fields = [err['loc'][0] for err in e.errors() if err['type'] == 'missing']
        if missing_fields:
            logger.error(f"Critical schema failure! Missing required fields: {missing_fields}")
            
        logger.error(f"Schema Validation Error Details: {e}")
        raise ValueError(f"Data failed strict schema validation. Errors: {e}")

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
def validate_agent_response(raw_response: str, schema_model: Optional[Type[BaseModel]] = None) -> Dict[str, Any]:
    """
    Centralized validation utility designed to wrap all agent outputs.
    Automatically repairs JSON, parses it, enforces the schema, and securely retries on failure.
    """
    try:
        # Step 1: Repair the raw JSON string
        repaired_str = repair_json(raw_response)
        
        # Step 2: Attempt standard JSON parsing
        parsed_data = json.loads(repaired_str)
        
        # Step 3: Enforce strict schema validation (if model provided)
        if schema_model:
            validated_data = validate_schema(parsed_data, schema_model)
            return validated_data
            
        logger.info("JSON successfully parsed (No schema provided).")
        return parsed_data
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON Parsing Error: {e}. Failed to parse: {repaired_str}")
        raise ValueError(f"Agent returned fatally malformed JSON: {e}")
    except ValueError as e:
        # Catch our custom schema validation errors and let tenacity trigger a retry
        logger.error(f"Agent response failed validation pipeline: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected critical error during validation: {e}")
        raise

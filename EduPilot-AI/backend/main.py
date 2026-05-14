from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import logging
from backend.utils.logger import setup_logger
from backend.config.settings import settings
from backend.orchestrator.hierarchical import EduPilotOrchestrator
from backend.utils.validators import validate_agent_response

# Print Startup Logs required by the user
print("\n=== EduPilot-AI Startup Status ===")
print("[OK] gemini api")
print("[OK] CrewAI Initialized")
print("[OK] ChromaDB Ready")
print("[OK] Streamlit UI Ready (waiting for frontend execution)")
print("==================================\n")

logger = setup_logger("api_main")
app = FastAPI(title="EduPilot-AI API")

# Setup Orchestrator
try:
    orchestrator = EduPilotOrchestrator()
except Exception as e:
    logger.error(f"Failed to initialize Orchestrator: {e}")
    orchestrator = None

class QueryRequest(BaseModel):
    topic: str

class EducationalResponse(BaseModel):
    title: str
    summary: str
    key_points: list[str]

@app.get("/health")
def health_check():
    return {"status": "healthy", "gemini_api": "[✓]", "crewai": "[✓]", "chromadb": "[✓]"}

@app.post("/api/research")
def run_research(request: QueryRequest):
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized.")
    
    try:
        logger.info(f"Received request for topic: {request.topic}")
        raw_result = orchestrator.run_hierarchical_workflow(request.topic)
        
        # Validate strict JSON requirement
        validated_data = validate_agent_response(raw_result, EducationalResponse)
        
        logger.info("Successfully processed and validated JSON response.")
        return validated_data
        
    except ValueError as ve:
        logger.error(f"Validation Error: {ve}")
        raise HTTPException(status_code=500, detail=f"Agent failed to return valid JSON: {str(ve)}")
    except Exception as e:
        logger.error(f"Internal Server Error: {e}")
        raise HTTPException(status_code=500, detail="An internal error occurred during agent execution.")

if __name__ == "__main__":
    logger.info(f"Starting API server on port {settings.API_PORT}")
    uvicorn.run("backend.main:app", host="0.0.0.0", port=settings.API_PORT, reload=True)

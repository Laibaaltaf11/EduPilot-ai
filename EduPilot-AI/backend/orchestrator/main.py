import json
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.utils.logger import setup_logger

# Import Agents
from backend.agents.query_router_agent import query_router
from backend.agents.retrieval_agent import retrieval_agent
from backend.agents.teaching_agent import teaching_agent
from backend.agents.resume_analyzer_agent import resume_analyzer
from backend.agents.skill_gap_agent import skill_gap_agent
from backend.agents.github_analyzer_agent import github_analyzer
from backend.agents.interview_planner_agent import interview_planner
from backend.agents.technical_interviewer_agent import technical_interviewer
from backend.agents.feedback_agent import feedback_agent

logger = setup_logger("master_orchestrator")

class MasterOrchestrator:
    def __init__(self):
        # Shared memory support to maintain execution state across pipelines
        self.shared_memory = {}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def _execute_study_pipeline(self, query: str) -> Dict[str, Any]:
        """STUDY PIPELINE: Retrieval Agent -> Teaching Agent"""
        logger.info("Executing Study Pipeline...")
        
        # 1. Retrieval
        retrieval_json = retrieval_agent.retrieve_and_score(query)
        retrieval_data = json.loads(retrieval_json) # JSON-only hand-off validation
        
        context = "\n".join(retrieval_data.get("retrieved_chunks", []))
        logger.info("[✓] Retrieval Agent Completed")
        
        # 2. Teaching
        teaching_json = teaching_agent.explain_concept(query, context)
        teaching_data = json.loads(teaching_json)
        logger.info("[✓] Teaching Agent Completed")
        
        return {
            "pipeline": "study",
            "retrieval_results": retrieval_data,
            "teaching_explanation": teaching_data
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def _execute_career_pipeline(self, resume_path: str, job_description: str, github_username: str) -> Dict[str, Any]:
        """CAREER PIPELINE: Resume Analyzer -> GitHub Analyzer -> Skill Gap"""
        logger.info("Executing Career Pipeline...")
        
        # 1. Resume Analyzer
        resume_json = resume_analyzer.analyze_resume(resume_path)
        resume_data = json.loads(resume_json)
        
        # 2. GitHub Analyzer
        github_json = github_analyzer.analyze_github(github_username)
        github_data = json.loads(github_json)
        
        # 3. Skill Gap Analyzer (utilizes the raw JSON outputs of the previous agents)
        skill_gap_json = skill_gap_agent.analyze_gap(resume_json, job_description)
        skill_gap_data = json.loads(skill_gap_json)
        
        return {
            "pipeline": "career",
            "resume_analysis": resume_data,
            "github_analysis": github_data,
            "skill_gap_analysis": skill_gap_data
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def _execute_interview_pipeline(self, resume_data: str, job_description: str, github_data: str, 
                                    interview_history: list = None, latest_answer: str = "") -> Dict[str, Any]:
        """INTERVIEW PIPELINE: Interview Planner -> Technical Interviewer -> Feedback Agent"""
        logger.info("Executing Interview Pipeline...")
        
        # 1. Interview Planner
        planner_json = interview_planner.generate_plan(resume_data, job_description, github_data)
        planner_data = json.loads(planner_json)
        logger.info("[✓] Interview Planner Ready")
        
        # If this is the start of the interview cycle
        if not interview_history and not latest_answer:
            return {
                "pipeline": "interview",
                "phase": "setup",
                "plan": planner_data
            }
            
        # 2. Technical Interviewer Turn
        turn_json = technical_interviewer.conduct_interview_turn(planner_json, interview_history or [], latest_answer)
        turn_data = json.loads(turn_json)
        
        # Update shared history memory
        updated_history = (interview_history or []) + [
            {"role": "user", "content": latest_answer},
            {"role": "assistant", "content": turn_data.get("next_question", "")}
        ]
        
        # 3. Feedback Agent
        # Triggered dynamically when the technical interviewer concludes
        is_concluded = "No" in turn_data.get("follow_up", "Yes") and len(updated_history) >= 6
        
        feedback_data = None
        if is_concluded:
            logger.info("Interview concluded. Triggering Feedback Agent...")
            feedback_json = feedback_agent.generate_feedback(updated_history)
            feedback_data = json.loads(feedback_json)

        return {
            "pipeline": "interview",
            "phase": "active" if not is_concluded else "concluded",
            "plan": planner_data,
            "current_turn": turn_data,
            "history": updated_history,
            "feedback": feedback_data
        }

    def process_request(self, payload: Dict[str, Any]) -> str:
        """
        MASTER FLOW: Routes incoming queries to the appropriate nested sequential pipeline.
        Enforces execution tracing, shared memory support, and returns unified RAW JSON.
        """
        try:
            query = payload.get("query", "")
            if not query:
                raise ValueError("Payload missing mandatory 'query' parameter.")
                
            logger.info(f"Master Orchestrator initiated for query: '{query[:50]}...'")
            
            # --- 1. QUERY ROUTER AGENT ---
            router_json = query_router.route_query(query)
            router_data = json.loads(router_json)
            intent = router_data.get("intent")
            next_pipeline = router_data.get("next_pipeline")
            
            logger.info(f"Execution Tracing -> Routed to pipeline: {next_pipeline} (Detected Intent: {intent})")
            
            # Track State in Shared Memory
            self.shared_memory["last_query"] = query
            self.shared_memory["last_intent"] = intent
            
            # --- 2. PIPELINE EXECUTION ---
            response_data = {}
            if intent == "study":
                response_data = self._execute_study_pipeline(query)
                
            elif intent == "career":
                resume_path = payload.get("resume_path", "outputs/resumes/sample.pdf")
                job_desc = payload.get("job_description", "Software Engineer")
                github_usr = payload.get("github_username", "octocat")
                response_data = self._execute_career_pipeline(resume_path, job_desc, github_usr)
                
            elif intent == "interview":
                resume_data = payload.get("resume_data", "Sample Resume Data")
                job_desc = payload.get("job_description", "Software Engineer")
                github_data = payload.get("github_data", "Sample GitHub Data")
                history = payload.get("history", [])
                answer = payload.get("latest_answer", "")
                
                response_data = self._execute_interview_pipeline(
                    resume_data, job_desc, github_data, history, answer
                )
            else:
                raise ValueError(f"CRITICAL: Unknown intent classified: {intent}")
                
            # --- 3. UNIFIED JSON RESPONSE ---
            final_response = {
                "status": "success",
                "orchestrator_routing": router_data,
                "execution_result": response_data,
                "shared_memory_snapshot": self.shared_memory
            }
            
            # Return strictly JSON payload back to the client/frontend
            return json.dumps(final_response)
            
        except Exception as e:
            logger.error(f"Execution Tracing Error in Orchestrator: {e}")
            error_response = {
                "status": "error",
                "message": str(e)
            }
            return json.dumps(error_response)

master_orchestrator = MasterOrchestrator()

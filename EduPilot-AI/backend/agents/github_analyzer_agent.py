import os
import time
import json
import base64
import requests
from typing import List, Dict
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.utils.logger import setup_logger

logger = setup_logger("github_analyzer_agent")

# Strict Pydantic output schema
class GitHubSchema(BaseModel):
    languages: List[str] = Field(
        ..., description="List of primary programming languages used by the developer."
    )
    frameworks: List[str] = Field(
        ..., description="List of inferred frameworks and libraries based on repositories."
    )
    projects: List[str] = Field(
        ..., description="A short list summarizing the most notable or complex projects."
    )
    developer_summary: str = Field(
        ..., description="A clear, concise summary of the developer's overall expertise and skill level."
    )

class GitHubAnalyzerAgent:
    def __init__(self):
        self.gemini = gemini_service
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        
        # Optionally support authenticated GitHub API calls to increase rate limits
        if self.github_token:
            self.headers["Authorization"] = f"token {self.github_token}"
            
        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start GitHubAnalyzerAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def fetch_repos(self, username: str) -> List[Dict]:
        """Fetch repositories from GitHub with dynamic rate limit handling."""
        url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=10"
        logger.info(f"Fetching GitHub repos for user: {username}")
        
        response = requests.get(url, headers=self.headers, timeout=15)
        
        # Handle Rate Limiting gracefully
        if response.status_code == 403 and 'X-RateLimit-Remaining' in response.headers:
            if response.headers['X-RateLimit-Remaining'] == '0':
                reset_time = int(response.headers.get('X-RateLimit-Reset', time.time() + 60))
                sleep_time = max(reset_time - int(time.time()), 1)
                logger.warning(f"GitHub API rate limit exceeded. Sleeping for {sleep_time} seconds...")
                time.sleep(sleep_time)
                response = requests.get(url, headers=self.headers, timeout=15)
                
        response.raise_for_status()
        return response.json()

    def fetch_readme(self, username: str, repo_name: str) -> str:
        """Fetch and decode README for a specific repository."""
        url = f"https://api.github.com/repos/{username}/{repo_name}/readme"
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                content = response.json().get("content", "")
                return base64.b64decode(content).decode("utf-8", errors='ignore')
        except Exception as e:
            logger.warning(f"Could not fetch README for {repo_name}: {e}")
        return ""

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def analyze_github(self, username: str) -> str:
        """
        Fetches GitHub data, parses readmes, uses Gemini to infer frameworks
        and expertise, and returns STRICT RAW JSON ONLY.
        """
        try:
            # 1. Fetch repositories
            repos = self.fetch_repos(username)
            if not repos:
                logger.warning(f"No repositories found for {username}.")
                empty_res = GitHubSchema(languages=[], frameworks=[], projects=[], developer_summary="No repositories found.")
                return json.dumps(empty_res.model_dump())

            # 2. Compile Repository context data
            repo_data = []
            for repo in repos[:5]: # Analyze top 5 recent/active repos to save token context
                readme_text = self.fetch_readme(username, repo["name"])
                # Truncate readme to avoid giant contexts, keeping the most dense info at the top
                readme_text = readme_text[:1200] if readme_text else "No README provided."
                repo_data.append({
                    "name": repo["name"],
                    "description": repo["description"] or "",
                    "language": repo["language"] or "Unknown",
                    "readme_snippet": readme_text
                })

            # 3. Formulate Prompt
            prompt = f"""
            You are an expert AI Tech Recruiter and Code Analyzer.
            Analyze the following recent GitHub repositories belonging to user '{username}'.
            
            Repositories Data:
            {json.dumps(repo_data, indent=2)}
            
            Task:
            1. Extract the primary `languages` used across these projects.
            2. Infer the `frameworks` and libraries based on the descriptions, README snippets, and context.
            3. Provide a list summarizing the notable `projects` (explain what they are briefly).
            4. Write a concise `developer_summary` detailing their overall expertise and coding focus.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this exact schema:
            {{
                "languages": ["Lang 1", "Lang 2"],
                "frameworks": ["Framework 1", "Framework 2"],
                "projects": ["Project 1 summary", "Project 2 summary"],
                "developer_summary": "Overall summary of skills..."
            }}
            Do NOT include markdown formatting, conversational text, or any backticks.
            """

            # 4. Generate & Validate with Gemini
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=GitHubSchema
            )
            
            logger.info(f"GitHub analysis complete for {username}. Extracted {len(validated_data['languages'])} languages & {len(validated_data['frameworks'])} frameworks.")
            
            # 5. Return JSON ONLY
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error analyzing GitHub for {username}: {e}")
            raise

github_analyzer = GitHubAnalyzerAgent()

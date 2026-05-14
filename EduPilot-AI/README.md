# EduPilot-AI

A production-grade Hybrid Hierarchical + Sequential Multi-Agent System for education.

## Setup Instructions

### 1. Where to place API Key
We use secure environment loading via `python-dotenv`.
1. Duplicate the `.env.example` file and rename it to `.env`.
2. Open the `.env` file and insert your Gemini API Key:
   ```env
   GEMINI_API_KEY=your-actual-api-key
   ```
   *Note: Ensure `.env` is listed in your `.gitignore` to prevent leaking your key.*

### 2. How to run project
1. **Install dependencies**: Make sure you have Python installed. Run the following command:
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the Backend (FastAPI)**: Keep this running in its own terminal.
   ```bash
   python -m backend.main
   ```
3. **Run the Frontend (Streamlit)**: In a new terminal window, start the UI.
   ```bash
   streamlit run frontend/app.py
   ```

### 3. How Agents Work
This system utilizes a **Hybrid Hierarchical + Sequential** architecture powered by CrewAI and Google's Gemini API.
- **Hierarchical Management**: The system is overseen by an `Educational Task Manager` agent that delegates tasks logically to sub-agents.
- **Sequential Execution**: Sub-agents like the `Content Researcher` and `JSON Output Formatter` complete their tasks in a distinct sequential pipeline.
- **RAG Integration**: Agents have access to vector-based memory (ChromaDB + Gemini Embeddings) to fetch contextual document knowledge (PyPDF parsed).
- **Strict Validations**: Once agents finish retrieving and synthesizing data, it flows through our `JSON Output Formatter` and is strictly validated via Pydantic on the backend before being sent to the user interface.

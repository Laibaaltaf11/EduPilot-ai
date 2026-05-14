import streamlit as st
import time

st.set_page_config(
    page_title="EduPilot-AI Command Center",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Injection for Futuristic UI
css = """
<style>
/* Base Dark Theme overrides */
.stApp {
    background-color: #0a0b10;
    background-image: radial-gradient(circle at 50% -20%, #1a1c29 0%, #0a0b10 80%);
    color: #e2e8f0;
}

/* Neon Typography */
.neon-title {
    font-size: 3rem;
    font-weight: 900;
    background: linear-gradient(90deg, #00f0ff 0%, #7000ff 50%, #ff007f 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0px;
    padding-bottom: 10px;
}

.sub-glow {
    color: #00f0ff;
    font-size: 1.2rem;
    font-weight: 500;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: -10px;
}

/* Glassmorphism Panels */
.glass-panel {
    background: rgba(20, 24, 34, 0.4);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
    margin-bottom: 20px;
    transition: transform 0.3s ease, border-color 0.3s ease;
}

.glass-panel:hover {
    border-color: rgba(0, 240, 255, 0.3);
    transform: translateY(-2px);
    box-shadow: 0 8px 32px 0 rgba(0, 240, 255, 0.15);
}

/* Terminal Window */
.terminal {
    background-color: #05050a;
    border: 1px solid #1f2333;
    border-left: 4px solid #ff007f;
    border-radius: 8px;
    padding: 20px;
    font-family: 'Fira Code', 'Courier New', monospace;
    color: #00ff88;
    box-shadow: inset 0 0 15px rgba(0,0,0,0.8);
    height: 100%;
}

/* Active Status Dot Animation */
@keyframes pulse {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(0, 255, 136, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(0, 255, 136, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(0, 255, 136, 0); }
}

.status-indicator {
    height: 12px;
    width: 12px;
    background-color: #00ff88;
    border-radius: 50%;
    display: inline-block;
    animation: pulse 2s infinite;
    margin-right: 8px;
}

/* Custom expanders */
div[data-testid="stExpander"] {
    background: rgba(20, 24, 34, 0.3);
    border: 1px solid rgba(0, 240, 255, 0.2);
    border-radius: 8px;
}

/* Custom Metrics */
div[data-testid="stMetricValue"] {
    color: #00f0ff !important;
}
</style>
"""
st.markdown(css, unsafe_allow_html=True)

# Helper function to visualize the AGENT THINKING PROCESS
def simulate_agent_thinking(pipeline_type="study"):
    with st.status("🧠 Initiating Multi-Agent Orchestration...", expanded=True) as status:
        time.sleep(0.6)
        st.write("⚡ `[Query Router]` Classifying Intent...")
        time.sleep(0.8)
        st.write("⚙️ `[Master Orchestrator]` Routing to appropriate pipeline...")
        
        if pipeline_type == "study":
            time.sleep(0.8)
            st.write("📚 `[Retrieval Agent]` Searching ChromaDB Vector Space...")
            time.sleep(1.2)
            st.write("🎓 `[Teaching Agent]` Synthesizing Context and Generating Explanation...")
        elif pipeline_type == "career":
            time.sleep(0.8)
            st.write("📄 `[Resume Analyzer]` Parsing PDF and extracting skills...")
            time.sleep(1.0)
            st.write("💻 `[GitHub Analyzer]` Fetching repositories and inferring frameworks...")
            time.sleep(1.2)
            st.write("📊 `[Skill Gap Agent]` Cross-referencing candidate data against JD...")
            
        time.sleep(0.6)
        status.update(label="Agent Pipeline Complete! Returning unified JSON payload.", state="complete", expanded=False)

# Sidebar Design
with st.sidebar:
    st.markdown("<h2 class='neon-title' style='font-size: 2rem;'>EduPilot-AI</h2>", unsafe_allow_html=True)
    st.markdown("<span class='status-indicator'></span><span style='color:#00ff88; font-weight: bold;'>SYSTEM ONLINE</span>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    page = st.radio(
        "COMMAND MODULES",
        ["Dashboard", "Study Mentor", "Career Copilot", "AI Mock Interview"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### 🤖 Active Agents Directory")
    st.markdown("⚡ **Query Router** (Intent Classification)")
    st.markdown("📚 **Retrieval Agent** (Vector Search)")
    st.markdown("🎓 **Teaching Agent** (Explanations)")
    st.markdown("📄 **Resume Analyzer** (Extraction)")
    st.markdown("📊 **Skill Gap Agent** (ATS Scoring)")
    st.markdown("💻 **GitHub Analyzer** (Code Inference)")
    st.markdown("📅 **Interview Planner** (Adaptive Setup)")
    st.markdown("🎙️ **Tech Interviewer** (Live Q&A)")
    st.markdown("📝 **Feedback Agent** (Evaluation)")

# Page Content Routers
if page == "Dashboard":
    st.markdown("<div style='text-align: center;'><h1 class='neon-title'>COMMAND CENTER</h1><p class='sub-glow'>Multi-Agent Architecture Overview</p></div><br>", unsafe_allow_html=True)
    
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("System Uptime", "99.9%", "+0.1%")
    with col2:
        st.metric("Active Pipelines", "3 / 3", "Optimal")
    with col3:
        st.metric("Avg Hand-off Latency", "1.2s", "-0.3s")
    with col4:
        st.metric("Memory Vectors", "24,592", "+1,024")
    st.markdown("</div>", unsafe_allow_html=True)
    
    colA, colB = st.columns([2, 1])
    with colA:
        st.markdown("<div class='glass-panel'><h3>Live Orchestration Feed</h3>", unsafe_allow_html=True)
        st.markdown("""
        <div class='terminal'>
        > [SYSTEM] Master Orchestrator Initialized<br>
        > [INFO] Loading Gemini API Connections: 100%<br>
        > [INFO] Booting ChromaDB Engine: 100%<br>
        > [EVENT] Incoming Request ID: #4492A<br>
        > [AGENT] Query Router: Intent classified as 'Career'<br>
        > [ORCHESTRATOR] Launching Career Pipeline...<br>
        > [AGENT] Resume Analyzer: PDF Parsed. JSON Schema Validated.<br>
        > [AGENT] GitHub Analyzer: Rate Limit Check Passed.<br>
        > [AGENT] Skill Gap Agent: Computing ATS Match Percentage...<br>
        > <span style='color:#00f0ff;'>[SUCCESS] Unified JSON payload delivered.</span>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with colB:
        st.markdown("<div class='glass-panel'><h3>Pipeline Diagram</h3>", unsafe_allow_html=True)
        st.info("Hierarchical + Sequential Architecture loaded and active.")
        st.code("""
USER
 ↓
ROUTER ─→ Study
       ├→ Career
       └→ Interview
        """, language="text")
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "Study Mentor":
    st.markdown("<h1 class='neon-title'>STUDY MENTOR</h1><p class='sub-glow'>RAG-Powered Academic Assistant</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
        st.subheader("📚 Knowledge Base")
        st.file_uploader("Upload Course Material (PDF)", type=["pdf"])
        st.success("✅ Neural Networks Chapter 4.pdf")
        st.success("✅ Calculus II Syllabus.pdf")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='glass-panel' style='min-height: 500px;'>", unsafe_allow_html=True)
        query = st.chat_input("Ask a question about your materials...")
        if query:
            with st.chat_message("user"):
                st.write(query)
                
            simulate_agent_thinking("study")
            
            with st.chat_message("assistant"):
                st.markdown("**Explanation:**\n\nA **Neural Network** is a computational model inspired by the human brain. According to your uploaded PDF, it consists of interconnected layers of artificial neurons that process data and recognize complex patterns.")
                
                with st.expander("🔍 View Agent Retrieval Data"):
                    st.json({
                        "retrieved_chunks": [
                            "Artificial neural networks are composed of node layers, containing an input layer, one or more hidden layers, and an output layer..."
                        ],
                        "relevance_score": 0.92,
                        "difficulty_level": "Beginner"
                    })
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "Career Copilot":
    st.markdown("<h1 class='neon-title'>CAREER COPILOT</h1><p class='sub-glow'>Resume & GitHub Optimization Pipeline</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
        st.subheader("Candidate Details")
        st.file_uploader("Upload Resume (PDF)", type=["pdf"])
        st.text_area("Target Job Description", height=100, placeholder="Paste JD here...")
        st.text_input("GitHub Username", placeholder="e.g., torvalds")
        
        if st.button("🚀 Execute Career Analysis", use_container_width=True):
            simulate_agent_thinking("career")
            st.session_state['career_run'] = True
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        if st.session_state.get('career_run'):
            st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
            st.subheader("ATS Match Score")
            st.progress(85)
            st.markdown("<h1 style='text-align: center; color: #00ff88; font-size: 4rem; margin: 0;'>85%</h1>", unsafe_allow_html=True)
            
            st.subheader("Missing Skills Detected")
            st.error("⚠️ Docker, Kubernetes, GraphQL")
            
            with st.expander("📝 Actionable Roadmap"):
                st.markdown("1. Review **Docker** containerization basics.\n2. Complete a **Kubernetes** orchestration tutorial.\n3. Implement a **GraphQL** endpoint in your next project based on your GitHub focus.")
            st.markdown("</div>", unsafe_allow_html=True)

elif page == "AI Mock Interview":
    st.markdown("<h1 class='neon-title'>AI MOCK INTERVIEW</h1><p class='sub-glow'>Adaptive Technical Interview Simulation</p>", unsafe_allow_html=True)
    
    if not st.session_state.get('interview_started'):
        st.markdown("<div class='glass-panel' style='text-align: center;'>", unsafe_allow_html=True)
        st.markdown("<h3>Ready to begin?</h3>", unsafe_allow_html=True)
        st.markdown("<p>The <b>Interview Planner Agent</b> has generated an adaptive technical interview based on your parsed Resume and GitHub data.</p>", unsafe_allow_html=True)
        if st.button("▶️ START INTERVIEW", type="primary"):
            st.session_state['interview_started'] = True
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        colA, colB = st.columns([2, 1])
        with colA:
            st.markdown("<div class='glass-panel' style='min-height: 500px;'>", unsafe_allow_html=True)
            st.subheader("Live Interview Terminal")
            st.markdown("""
            <div class='terminal'>
            > [AI] Let's begin. I see from your GitHub you've used React frequently. Can you explain the difference between Virtual DOM and Shadow DOM?<br><br>
            > [YOU] Virtual DOM is a concept where a virtual representation of a UI is kept in memory and synced with the real DOM. Shadow DOM is a browser technology designed for scoping variables and CSS in web components.<br><br>
            <span style='color: #ff007f;'>> [AI] Typing next question...</span>
            </div>
            """, unsafe_allow_html=True)
            
            st.chat_input("Enter your answer here...")
            st.markdown("</div>", unsafe_allow_html=True)
            
        with colB:
            st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
            st.subheader("Agent Reasoning Feed")
            st.info("**Current Difficulty:** Intermediate")
            
            with st.expander("⚙️ Internal Agent Evaluation", expanded=True):
                st.json({
                    "evaluation_notes": "Candidate correctly identified Virtual DOM mechanism. Shadow DOM explanation was technically accurate but slightly brief.",
                    "follow_up": "No, moving to next topic.",
                    "next_question": "Can you walk me through how you would optimize a React application that is experiencing slow re-renders?"
                })
                
            st.markdown("</div>", unsafe_allow_html=True)
            
            if st.button("🛑 End Interview & Generate Feedback", use_container_width=True):
                with st.spinner("Feedback Agent is generating final report..."):
                    time.sleep(2)
                st.session_state['interview_started'] = False
                st.success("Feedback generated successfully. Final Score: 88/100")
                time.sleep(1)
                st.rerun()

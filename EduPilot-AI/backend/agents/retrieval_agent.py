import json
from typing import List
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from backend.services.gemini_service import gemini_service
from backend.rag.vector_store import vector_manager
from backend.utils.logger import setup_logger

logger = setup_logger("retrieval_agent")

# Strict Pydantic output schema
class RetrievalSchema(BaseModel):
    retrieved_chunks: List[str] = Field(
        ..., description="List of relevant text chunks retrieved."
    )
    sources: List[str] = Field(
        ..., description="List of source document identifiers or metadata sources."
    )
    relevance_score: float = Field(
        ..., description="An overall relevance score between 0.0 and 1.0 indicating how well the chunks answer the query."
    )

class RetrievalAgent:
    def __init__(self):
        self.gemini = gemini_service
        self.vector_store = vector_manager.vectorstore

        if not self.gemini:
            raise RuntimeError("Gemini Service is not initialized. Cannot start RetrievalAgent.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10), reraise=True)
    def retrieve_and_score(self, query: str, top_k: int = 4) -> str:
        """
        Performs semantic top-k retrieval from ChromaDB, uses Gemini to compute 
        relevance scoring, and returns STRICT RAW JSON ONLY.
        """
        try:
            logger.info(f"Executing semantic retrieval for: '{query}' (top_k={top_k})")
            
            # 1. Semantic Retrieval & Top-K Search
            docs = self.vector_store.similarity_search(query, k=top_k)
            
            if not docs:
                logger.warning("No chunks found in Vector Store.")
                empty_resp = RetrievalSchema(retrieved_chunks=[], sources=[], relevance_score=0.0)
                return json.dumps(empty_resp.model_dump())

            # 2. Source Tracking & Context Assembly
            context_blocks = []
            sources_set = set()
            
            for doc in docs:
                context_blocks.append(doc.page_content)
                # Track source from metadata, fallback to chunk_index
                source = doc.metadata.get("source", f"chunk_{doc.metadata.get('chunk_index', 'unknown')}")
                sources_set.add(source)

            context_str = "\n\n---CHUNK---\n\n".join(context_blocks)
            sources_list = list(sources_set)

            # 3. Relevance Scoring via Gemini
            prompt = f"""
            You are an expert Retrieval Evaluation Agent.
            Evaluate the relevance of the following retrieved chunks to the user's query.
            
            User Query: "{query}"
            
            Retrieved Chunks:
            {context_str}
            
            Sources Provided:
            {sources_list}
            
            Task:
            1. Analyze the retrieved chunks against the query.
            2. Determine an overall `relevance_score` between 0.0 and 1.0 (where 1.0 means the chunks perfectly answer the query).
            3. Populate the exact retrieved chunks, the list of sources provided, and your score into the output.

            CRITICAL INSTRUCTION: You MUST return your final answer as STRICT RAW JSON ONLY matching this schema:
            {{
                "retrieved_chunks": ["chunk text 1", "chunk text 2"],
                "sources": ["source 1", "source 2"],
                "relevance_score": 0.0
            }}
            Do NOT include markdown formatting or conversational text.
            """

            # 4. Generation, validation, and JSON strict formatting
            validated_data = self.gemini.generate_json_response(
                prompt=prompt,
                schema_model=RetrievalSchema
            )
            
            logger.info(f"Retrieval complete. Score: {validated_data['relevance_score']} | Sources Tracked: {len(validated_data['sources'])}")
            
            return json.dumps(validated_data)

        except Exception as e:
            logger.error(f"Error during retrieval operations: {e}")
            raise

retrieval_agent = RetrievalAgent()

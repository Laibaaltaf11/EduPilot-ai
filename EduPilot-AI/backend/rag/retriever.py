import json
from backend.rag.vector_store import vector_manager
from backend.utils.logger import setup_logger

logger = setup_logger("retriever")

class SemanticRetriever:
    def __init__(self):
        # Default top k = 4
        self.retriever = vector_manager.get_retriever(search_k=4)

    def retrieve_context(self, query: str) -> str:
        """
        Performs similarity search and returns matches strictly as JSON.
        """
        try:
            logger.info(f"Performing similarity search for: {query}")
            
            # Execute retrieval
            docs = self.retriever.invoke(query)
            
            logger.info("[✓] Similarity Search Complete")
            
            results = []
            for doc in docs:
                results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })
                
            return json.dumps({
                "status": "success", 
                "query": query, 
                "results": results
            })
            
        except Exception as e:
            logger.error(f"Error during similarity search: {e}")
            return json.dumps({"status": "error", "message": str(e)})

semantic_retriever = SemanticRetriever()

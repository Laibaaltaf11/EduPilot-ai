import os
import json
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document

from backend.config.settings import settings
from backend.utils.logger import setup_logger

logger = setup_logger("vector_store")

class VectorStoreManager:
    def __init__(self):
        try:
            self.persist_directory = settings.CHROMA_DB_DIR
            if not os.path.exists(self.persist_directory):
                os.makedirs(self.persist_directory)

            # We use Gemini embeddings via Langchain for seamless ChromaDB integration
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.GEMINI_API_KEY
            )

            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            logger.info("ChromaDB Vector Store initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize Vector Store: {e}")
            raise

    def store_chunks_from_json(self, json_chunks_str: str) -> str:
        """
        Parses JSON chunks (from ingest.py) and stores them in ChromaDB.
        Returns JSON status.
        """
        try:
            data = json.loads(json_chunks_str)
            if data.get("status") == "error":
                raise ValueError(f"Cannot store chunks: {data.get('message')}")
            
            chunks_data = data.get("chunks", [])
            documents = [
                Document(page_content=c["page_content"], metadata=c["metadata"]) 
                for c in chunks_data
            ]
            
            if documents:
                self.vectorstore.add_documents(documents)
                logger.info(f"Stored {len(documents)} document chunks in ChromaDB.")
                logger.info("[✓] Embeddings Stored")
                return json.dumps({"status": "success", "stored_count": len(documents)})
            else:
                return json.dumps({"status": "success", "stored_count": 0, "message": "No chunks to store"})
                
        except Exception as e:
            logger.error(f"Failed to store embeddings: {e}")
            return json.dumps({"status": "error", "message": str(e)})

    def get_retriever(self, search_k: int = 4):
        return self.vectorstore.as_retriever(search_kwargs={"k": search_k})

vector_manager = VectorStoreManager()

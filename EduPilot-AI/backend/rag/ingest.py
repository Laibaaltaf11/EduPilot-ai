import os
import json
from langchain_community.document_loaders import PyPDFLoader
from backend.rag.chunker import SemanticChunker
from backend.utils.logger import setup_logger

logger = setup_logger("ingest")

class PDFIngestor:
    def __init__(self):
        self.chunker = SemanticChunker()
        self.upload_dir = "uploads/"
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

    def process_pdf(self, file_path: str) -> str:
        """
        Extracts text from PDF, chunks it, and returns JSON representation 
        of chunks with metadata.
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"PDF file not found at {file_path}")

            logger.info(f"Extracting text from: {file_path}")
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            
            # Semantic chunking
            chunks = self.chunker.chunk_documents(documents)
            
            logger.info("[✓] PDF Processed")
            
            # Format output as JSON strictly
            result = []
            for chunk in chunks:
                result.append({
                    "page_content": chunk.page_content,
                    "metadata": chunk.metadata
                })
            
            return json.dumps({"status": "success", "chunks": result})
        except Exception as e:
            logger.error(f"Failed to process PDF {file_path}: {e}")
            return json.dumps({"status": "error", "message": str(e)})

ingestor = PDFIngestor()

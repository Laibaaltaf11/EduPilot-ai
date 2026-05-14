from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List
from langchain_core.documents import Document
from backend.utils.logger import setup_logger

logger = setup_logger("chunker")

class SemanticChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )

    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Splits extracted text into semantic chunks with overlap and metadata."""
        try:
            chunks = self.text_splitter.split_documents(documents)
            
            # Add additional metadata support
            for i, chunk in enumerate(chunks):
                if "chunk_index" not in chunk.metadata:
                    chunk.metadata["chunk_index"] = i
            
            logger.info(f"Successfully created {len(chunks)} chunks with {self.chunk_overlap} overlap.")
            return chunks
        except Exception as e:
            logger.error(f"Error during semantic chunking: {e}")
            raise

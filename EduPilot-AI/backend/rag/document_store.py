import os
# pyrefly: ignore [missing-import]
from langchain_community.document_loaders import PyPDFLoader
# pyrefly: ignore [missing-import]
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from backend.config.settings import settings
from backend.utils.logger import setup_logger

logger = setup_logger("rag_store")

class DocumentStore:
    def __init__(self):
        try:
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.GEMINI_API_KEY
            )
            self.persist_directory = settings.CHROMA_DB_DIR
            
            if not os.path.exists(self.persist_directory):
                os.makedirs(self.persist_directory)

            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            logger.info("[✓] ChromaDB Ready")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise

    def process_and_add_pdf(self, file_path: str):
        """Load a PDF, split it, and add to vector store."""
        try:
            logger.info(f"Processing PDF: {file_path}")
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, 
                chunk_overlap=100
            )
            chunks = text_splitter.split_documents(documents)
            
            self.vectorstore.add_documents(chunks)
            logger.info(f"Successfully added {len(chunks)} chunks to vector store.")
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {e}")
            raise

    def get_retriever(self):
        return self.vectorstore.as_retriever(search_kwargs={"k": 4})

# Singleton instance
try:
    document_store = DocumentStore()
except Exception:
    document_store = None

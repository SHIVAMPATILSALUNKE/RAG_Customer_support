# rag_engine.py
# This is the BRAIN of our RAG system
# It handles: Loading documents, Chunking, Embedding, Storing, Retrieving

import os
import sys
from typing import List, Dict, Any

# LangChain imports for document handling
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

# Import our settings
from config import (
    DOCUMENTS_FOLDER, VECTOR_DB_PATH, COLLECTION_NAME,
    CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL, TOP_K_RESULTS
)


# ============================================================
# STEP 1: DOCUMENT LOADER
# ============================================================
class DocumentLoader:
    """
    This class loads documents from the documents folder.
    
    Simple explanation:
    - It reads PDF or TXT files
    - Returns the content as text
    """
    
    def load_documents(self) -> List[Document]:
        """
        Load all documents from the documents folder.
        
        Returns:
            List of Document objects (each has page_content and metadata)
        """
        all_documents = []
        
        # Check if documents folder exists
        if not os.path.exists(DOCUMENTS_FOLDER):
            print(f"❌ Error: '{DOCUMENTS_FOLDER}' folder not found!")
            print(f"   Please create a '{DOCUMENTS_FOLDER}' folder and add your files.")
            return []
        
        # Get all files in the documents folder
        files = os.listdir(DOCUMENTS_FOLDER)
        
        if not files:
            print(f"❌ No files found in '{DOCUMENTS_FOLDER}' folder!")
            return []
        
        # Process each file
        for filename in files:
            filepath = os.path.join(DOCUMENTS_FOLDER, filename)
            
            print(f"📄 Loading: {filename}")
            
            try:
                # Handle PDF files
                if filename.endswith(".pdf"):
                    loader = PyPDFLoader(filepath)
                    docs = loader.load()
                    all_documents.extend(docs)
                    print(f"   ✅ Loaded PDF: {len(docs)} pages")
                
                # Handle TXT files
                elif filename.endswith(".txt"):
                    loader = TextLoader(filepath, encoding="utf-8")
                    docs = loader.load()
                    all_documents.extend(docs)
                    print(f"   ✅ Loaded TXT: {len(docs)} sections")
                
                else:
                    print(f"   ⚠️  Skipping unsupported file: {filename}")
            
            except Exception as e:
                print(f"   ❌ Error loading {filename}: {str(e)}")
        
        print(f"\n✅ Total documents loaded: {len(all_documents)}")
        return all_documents


# ============================================================
# STEP 2: TEXT CHUNKER
# ============================================================
class TextChunker:
    """
    This class splits large documents into smaller chunks.
    
    Simple explanation:
    - Imagine you have a 100-page book
    - You cut it into small pieces (chunks) of ~500 characters each
    - Each chunk is small enough for the AI to process
    - Chunks overlap slightly so we don't lose context
    
    Example:
    Original: "Hello World. This is RAG. RAG is great."
    Chunk 1:  "Hello World. This is RAG."
    Chunk 2:  "This is RAG. RAG is great."  (overlaps with chunk 1)
    """
    
    def __init__(self):
        # RecursiveCharacterTextSplitter splits on sentences, then words
        # It tries to keep natural boundaries (paragraphs, sentences)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,        # Max characters per chunk
            chunk_overlap=CHUNK_OVERLAP,   # Characters to overlap
            length_function=len,           # How to measure length
            separators=["\n\n", "\n", ". ", " ", ""]  # Split order preference
        )
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks.
        
        Input:  List of large documents
        Output: List of small chunks
        """
        print(f"\n🔪 Splitting {len(documents)} documents into chunks...")
        
        chunks = self.splitter.split_documents(documents)
        
        print(f"✅ Created {len(chunks)} chunks")
        print(f"   Chunk size: {CHUNK_SIZE} characters")
        print(f"   Chunk overlap: {CHUNK_OVERLAP} characters")
        
        # Show a sample chunk for understanding
        if chunks:
            print(f"\n📝 Sample chunk preview:")
            print(f"   '{chunks[0].page_content[:100]}...'")
        
        return chunks


# ============================================================
# STEP 3: EMBEDDING ENGINE
# ============================================================
class EmbeddingEngine:
    """
    This class converts text to numbers (vectors/embeddings).
    
    Simple explanation:
    - Computers can't understand words directly
    - We convert words to lists of numbers
    - Similar words get similar numbers
    - Example: "cat" and "kitten" get similar vectors
               "cat" and "airplane" get very different vectors
    
    The model we use: all-MiniLM-L6-v2
    - It's free, runs locally on your computer
    - Converts any text to a list of 384 numbers
    """
    
    def __init__(self):
        print(f"\n🧠 Loading embedding model: {EMBEDDING_MODEL}")
        print("   (This may take a moment on first run - downloading model...)")
        
        # Initialize the embedding model
        # device='cpu' means run on CPU (no GPU needed)
        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
        
        print("   ✅ Embedding model loaded!")
    
    def get_embeddings(self):
        """Return the embedding model for use by ChromaDB"""
        return self.embeddings


# ============================================================
# STEP 4: VECTOR STORE MANAGER
# ============================================================
class VectorStoreManager:
    """
    This class manages ChromaDB - our vector database.
    
    Simple explanation:
    - After converting text to numbers, we need to store them
    - ChromaDB stores these numbers efficiently
    - When you search, it finds the most similar numbers
    - Similar numbers = similar meaning = relevant content
    
    Think of it like:
    - Library catalog that organizes books by topic
    - When you search "refund", it finds all refund-related pages
    """
    
    def __init__(self, embedding_engine: EmbeddingEngine):
        self.embeddings = embedding_engine.get_embeddings()
        self.vector_store = None
    
    def create_vector_store(self, chunks: List[Document]) -> None:
        """
        Create a new vector store from document chunks.
        
        Process:
        1. Take each chunk of text
        2. Convert to numbers using embedding model
        3. Store numbers in ChromaDB
        """
        print(f"\n💾 Creating vector store in '{VECTOR_DB_PATH}'...")
        
        # Create the vector store
        # This automatically embeds all chunks and stores them
        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            collection_name=COLLECTION_NAME,
            persist_directory=VECTOR_DB_PATH
        )
        
        print(f"✅ Vector store created with {len(chunks)} chunks!")
    
    def load_vector_store(self) -> bool:
        """
        Load an existing vector store from disk.
        
        Returns True if loaded successfully, False if not found.
        """
        print(f"\n📂 Loading existing vector store from '{VECTOR_DB_PATH}'...")
        
        try:
            self.vector_store = Chroma(
                collection_name=COLLECTION_NAME,
                embedding_function=self.embeddings,
                persist_directory=VECTOR_DB_PATH
            )
            
            # Check if it has any documents
            count = self.vector_store._collection.count()
            
            if count == 0:
                print("   ⚠️  Vector store is empty. Need to process documents.")
                return False
            
            print(f"   ✅ Loaded vector store with {count} chunks!")
            return True
        
        except Exception as e:
            print(f"   ❌ Could not load vector store: {str(e)}")
            return False
    
    def get_retriever(self):
        """
        Get the retriever object for searching.
        
        The retriever:
        - Takes a query text
        - Converts it to numbers
        - Finds the most similar chunks in the database
        - Returns the top K most relevant chunks
        """
        if self.vector_store is None:
            raise ValueError("Vector store not initialized!")
        
        return self.vector_store.as_retriever(
            search_type="similarity",  # Find similar content
            search_kwargs={"k": TOP_K_RESULTS}  # Return top 3 results
        )


# ============================================================
# STEP 5: RETRIEVER - THE SEARCH ENGINE
# ============================================================
class RAGRetriever:
    """
    This class retrieves relevant information for a query.
    
    Simple explanation:
    - You ask a question
    - It searches the database for relevant chunks
    - Returns the most relevant pieces of information
    
    Example:
    Query: "How do I get a refund?"
    Returns: Chunks about refund policy
    """
    
    def __init__(self, vector_store_manager: VectorStoreManager):
        self.retriever = vector_store_manager.get_retriever()
    
    def retrieve(self, query: str) -> Dict[str, Any]:
        """
        Retrieve relevant chunks for a query.
        
        Input:  User's question (string)
        Output: Dictionary with retrieved chunks and formatted context
        """
        print(f"\n🔍 Searching for relevant information...")
        
        # Get relevant documents
        relevant_docs = self.retriever.invoke(query)
        
        if not relevant_docs:
            print("   ⚠️  No relevant documents found!")
            return {
                "query": query,
                "context": "",
                "sources": [],
                "found": False
            }
        
        # Format the retrieved chunks into context
        context_parts = []
        sources = []
        
        for i, doc in enumerate(relevant_docs):
            context_parts.append(f"[Source {i+1}]: {doc.page_content}")
            sources.append({
                "chunk_number": i + 1,
                "content": doc.page_content,
                "metadata": doc.metadata
            })
        
        # Join all chunks into one context string
        full_context = "\n\n".join(context_parts)
        
        print(f"   ✅ Found {len(relevant_docs)} relevant chunks")
        
        return {
            "query": query,
            "context": full_context,
            "sources": sources,
            "found": True
        }


# ============================================================
# MAIN RAG ENGINE - Combines Everything
# ============================================================
class RAGEngine:
    """
    Main RAG Engine that combines all components.
    
    This is the master class that:
    1. Loads documents (DocumentLoader)
    2. Splits them (TextChunker)  
    3. Creates embeddings (EmbeddingEngine)
    4. Stores in database (VectorStoreManager)
    5. Retrieves for queries (RAGRetriever)
    """
    
    def __init__(self):
        print("=" * 60)
        print("🚀 Initializing RAG Engine...")
        print("=" * 60)
        
        # Initialize all components
        self.doc_loader = DocumentLoader()
        self.chunker = TextChunker()
        self.embedding_engine = EmbeddingEngine()
        self.vector_store_manager = VectorStoreManager(self.embedding_engine)
        self.retriever = None
    
    def setup(self, force_reload: bool = False):
        """
        Setup the RAG system.
        
        If vector store already exists: Load it (faster)
        If not: Process documents and create it (slower, first time only)
        
        force_reload=True: Always reprocess documents (use when PDF changes)
        """
        
        # Try to load existing vector store first
        if not force_reload:
            loaded = self.vector_store_manager.load_vector_store()
            
            if loaded:
                print("\n✅ Using existing vector store (faster startup)")
                self.retriever = RAGRetriever(self.vector_store_manager)
                return
        
        # If not loaded, process documents from scratch
        print("\n📚 Processing documents from scratch...")
        
        # Load documents
        documents = self.doc_loader.load_documents()
        
        if not documents:
            print("❌ No documents found! Please add files to 'documents' folder.")
            sys.exit(1)
        
        # Split into chunks
        chunks = self.chunker.split_documents(documents)
        
        # Create vector store
        self.vector_store_manager.create_vector_store(chunks)
        
        # Initialize retriever
        self.retriever = RAGRetriever(self.vector_store_manager)
        
        print("\n✅ RAG Engine setup complete!")
    
    def retrieve_context(self, query: str) -> Dict[str, Any]:
        """
        Main method to retrieve context for a query.
        
        Input:  User question
        Output: Relevant context from knowledge base
        """
        if self.retriever is None:
            raise ValueError("RAG Engine not setup! Call setup() first.")
        
        return self.retriever.retrieve(query)
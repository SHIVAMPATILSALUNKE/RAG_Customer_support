# config.py
# This file contains all the settings for our RAG system
# Think of this as the "control panel" of our application

import os
from dotenv import load_dotenv
# ============================================================
# API CONFIGURATION
# ============================================================
# Your Groq API key - Replace with your actual key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # <-- PASTE YOUR KEY HERE

# ============================================================
# FILE PATHS
# ============================================================
# Where we store documents (PDFs, TXTs)
DOCUMENTS_FOLDER = "documents"

# Where ChromaDB will store embeddings
VECTOR_DB_PATH = "vector_db"

# Name of our collection in ChromaDB
COLLECTION_NAME = "customer_support_docs"

# ============================================================
# CHUNKING SETTINGS
# ============================================================
# How many characters per chunk
# Think of chunks like paragraphs - not too big, not too small
CHUNK_SIZE = 500

# How many characters overlap between chunks
# This helps avoid losing context at chunk boundaries
CHUNK_OVERLAP = 50

# ============================================================
# RETRIEVAL SETTINGS
# ============================================================
# How many chunks to retrieve for each query
# More chunks = more context but slower
TOP_K_RESULTS = 3

# ============================================================
# EMBEDDING MODEL
# ============================================================
# We use a free local model from HuggingFace
# This converts text to numbers (vectors)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ============================================================
# LLM SETTINGS
# ============================================================
# The AI model that generates answers
LLM_MODEL = "llama3-8b-8192"  # Fast and free on Groq

# Temperature: 0 = focused/accurate, 1 = creative
LLM_TEMPERATURE = 0.1

# ============================================================
# CONFIDENCE THRESHOLD
# ============================================================
# If AI confidence is below this, escalate to human
# We simulate this based on response content
CONFIDENCE_THRESHOLD = 0.5

# ============================================================
# HITL SETTINGS
# ============================================================
# Keywords that trigger human escalation
ESCALATION_KEYWORDS = [
    "urgent", "emergency", "angry", "frustrated", "lawsuit",
    "legal", "complaint", "unacceptable", "terrible", "worst",
    "scam", "fraud", "cheat", "manager", "supervisor"
]

# Phrases that indicate AI doesn't know the answer
UNCERTAINTY_PHRASES = [
    "i don't know", "i'm not sure", "cannot find", 
    "no information", "not available", "unclear",
    "i cannot", "i do not have"
]
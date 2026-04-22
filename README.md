# RAG-Based Customer Support Assistant

## What This Does
A smart customer support chatbot that:
- Reads your PDF/TXT knowledge base
- Answers questions using AI
- Escalates to humans when needed

## Quick Start
1. Add API key in config.py
2. Put PDF/TXT in documents/ folder
3. Run: python app.py

## Commands
- Type question → Get answer
- 'quit' → Exit
- 'reload' → Reload documents
- 'help' → Show help

## Project Structure
- app.py → Main application
- rag_engine.py → PDF loading, chunking, search
- graph_workflow.py → LangGraph flow
- hitl_module.py → Human escalation
- config.py → Settings

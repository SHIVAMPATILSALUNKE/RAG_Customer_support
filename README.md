# 🤖 Agentic RAG Customer Support Chatbot

An end-to-end Customer Support Chatbot built from scratch, powered by **Retrieval-Augmented Generation (RAG)** and **Agentic AI** workflows. Designed to provide accurate, context-aware answers from custom knowledge bases, this system features a deterministic **Human-in-the-Loop (HITL)** escalation protocol to seamlessly transfer complex, sensitive, or out-of-bounds queries to a human agent.

Built with scale and deployment in mind, this project represents a practical, high-impact application of Generative AI.

---

## 🌟 Key Features

- **Advanced RAG Pipeline:** Ingests raw enterprise documents (PDFs and TXTs), chunks them with optimal overlap, and stores them in a local **ChromaDB** vector database for rapid semantic retrieval.
- **Agentic Workflow Routing:** Utilizes **LangGraph** to create a deterministic state machine. The system doesn't just "guess"—it follows strict operational nodes (Retrieve -> Generate -> Evaluate -> Route).
- **Human-in-the-Loop (HITL) Safety Net:** Automatically monitors for edge cases to prevent AI hallucinations and poor customer experiences. It escalates to a human agent when:
  - The customer uses angry, urgent, or legal keywords.
  - The AI formulates a response indicating uncertainty (e.g., "I don't know").
  - The vector database fails to find relevant contextual data.
- **Local Embeddings:** Uses HuggingFace's `all-MiniLM-L6-v2` to generate vector embeddings entirely on local CPU, ensuring data privacy and minimizing external API dependencies.
- **Blazing Fast LLM Inference:** Powered by Groq's LPU inference engine utilizing the `llama-3.1-8b-instant` model for near real-time, highly empathetic responses.

---

## 🛠️ Tech Stack

- **Core AI/Routing:** LangChain, LangGraph
- **Vector Database:** ChromaDB
- **LLM Engine:** Groq API (`llama-3.1-8b-instant`)
- **Embeddings:** HuggingFace / Sentence Transformers (`all-MiniLM-L6-v2`)
- **Document Parsing:** PyPDF
- **Language:** Python

---

## 🧠 System Architecture

The project relies on a directed graph workflow to handle customer queries:

1. **[START] User Input:** The customer submits a query.
2. **Node 1: Context Retrieval:** The `RAGEngine` searches the ChromaDB vector store for relevant chunks matching the query.
3. **Node 2: Response Generation:** The Groq LLM synthesizes a response strictly based on the retrieved context.
4. **Node 3: Escalation Check (HITL):** The system evaluates the query, the retrieved context, and the AI's generated response against safety thresholds.
5. **Conditional Routing:** 
   - *Path A:* If the response is confident and safe, it outputs the AI response.
   - *Path B:* If triggers are hit, it routes to the simulated Human Agent Console.
6. **[END] Output:** Final response delivered to the customer.

---

## 📂 Project Structure

```text
├── app.py                 # Main CLI application and chat loop execution
├── config.py              # Centralized configuration (API keys, models, chunk sizes, thresholds)
├── graph_workflow.py      # LangGraph state definitions, nodes, and routing logic
├── hitl_module.py         # Human-in-the-Loop logic (Sentiment analysis, uncertainty detection)
├── rag_engine.py          # Document loading, chunking, embedding, and ChromaDB management
├── requirements.txt       # Python dependencies
└── documents/             # (Folder) Place your source PDFs and TXT files here
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python 3.9+ installed on your system.

### 2. Installation
Clone this repository and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configuration
Open `config.py` and configure your environment:
- Insert your Groq API key: `GROQ_API_KEY = "your_api_key_here"`
- Tweak parameters like `CHUNK_SIZE` (default: 500) or `LLM_TEMPERATURE` (default: 0.1) if necessary.

### 4. Add Knowledge Base Documents
Create a folder named `documents/` in the root directory.
Place your knowledge base files (e.g., `customer_support_knowledge.pdf`, `sample_support.txt`) inside this folder.

### 5. Run the Application
Start the interactive customer support console:
```bash
python app.py
```
*Note: On the first run, the system will download the local embedding model and build the ChromaDB vector database. This may take a few moments.*

---

## 💡 Usage Commands (CLI)

Once the application is running, you can interact with it directly in the terminal:
- **Type a question:** (e.g., *"How do I get a refund?"*)
- **`help`**: Displays available commands and example queries.
- **`reload`**: Hot-reloads the document folder and reconstructs the ChromaDB vector database (useful if you update your PDFs).
- **`quit` / `exit`**: Closes the application.

### Testing the Human-in-the-Loop (HITL)
To see the escalation routing in action, try typing a query that triggers the safety constraints:
- *"I am very angry about my order!"* (Triggers sentiment keyword)
- *"I want to file a lawsuit against your company."* (Triggers legal escalation)

---

## 👨‍💻 Developer
Developed by **Shivam Salunke**

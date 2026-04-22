# app.py
# This is the MAIN APPLICATION FILE
# Run this file to start the customer support chatbot
# Command: python app.py

import os
import sys
from typing import Dict, Any

# Import our modules
from config import GROQ_API_KEY
from rag_engine import RAGEngine
from graph_workflow import CustomerSupportGraph


# ============================================================
# DISPLAY FUNCTIONS
# ============================================================

def print_banner():
    """Print welcome banner"""
    print("\n" + "=" * 60)
    print("  🤖 RAG-Based Customer Support Assistant")
    print("  Powered by LangGraph + ChromaDB + Groq LLM")
    print("  With Human-in-the-Loop (HITL) Support")
    print("=" * 60)
    print()

def print_help():
    """Print help information"""
    print("\n📖 COMMANDS:")
    print("  Type your question and press Enter")
    print("  'quit' or 'exit' - Exit the application")
    print("  'reload' - Reload documents and rebuild knowledge base")
    print("  'help' - Show this help message")
    print()
    print("📌 EXAMPLE QUESTIONS:")
    print("  - How do I get a refund?")
    print("  - What is your shipping policy?")
    print("  - How do I reset my password?")
    print("  - What payment methods do you accept?")
    print()
    print("🚨 ESCALATION TRIGGERS (for testing HITL):")
    print("  - I am very angry about my order!")
    print("  - This is urgent, I need a manager!")
    print("  - I want to file a complaint")
    print()

def display_result(result: Dict[str, Any]):
    """
    Display the final result in a nice format.
    
    Shows:
    - Who handled it (AI or Human)
    - The response
    - Additional info (escalation details if applicable)
    """
    
    print("\n" + "=" * 60)
    print("📬 FINAL RESPONSE")
    print("=" * 60)
    
    # Show who handled it
    if result.get("escalated", False):
        print(f"👤 Handled by: HUMAN AGENT 🚨")
        print(f"📋 Escalation Reason: {result.get('escalation_reason', 'N/A')}")
    else:
        print(f"🤖 Handled by: AI ASSISTANT ✅")
    
    print(f"\n💬 Response:")
    print("-" * 40)
    print(result.get("final_response", "No response generated"))
    print("-" * 40)
    
    # Show sources if available and not escalated
    if not result.get("escalated") and result.get("sources"):
        print(f"\n📚 Information Sources: {len(result['sources'])} relevant sections found")
    
    print()


def check_setup():
    """
    Check if everything is set up correctly before starting.
    
    Checks:
    1. API key is set
    2. Documents folder exists and has files
    """
    
    errors = []
    warnings = []
    
    # Check API key
    if GROQ_API_KEY == "your_groq_api_key_here" or not GROQ_API_KEY:
        errors.append(
            "❌ GROQ_API_KEY not set in config.py!\n"
            "   Go to https://console.groq.com, get your API key,\n"
            "   and paste it in config.py"
        )
    
    # Check documents folder
    if not os.path.exists("documents"):
        errors.append(
            "❌ 'documents' folder not found!\n"
            "   Create a 'documents' folder and add PDF or TXT files."
        )
    elif not os.listdir("documents"):
        errors.append(
            "❌ 'documents' folder is empty!\n"
            "   Add at least one PDF or TXT file to the 'documents' folder."
        )
    
    # Show errors if any
    if errors:
        print("\n🛑 SETUP ERRORS FOUND:")
        for error in errors:
            print(f"\n{error}")
        print("\n⚠️  Please fix these errors and run again.")
        return False
    
    return True


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    """
    Main application function.
    
    Flow:
    1. Check setup
    2. Initialize RAG Engine
    3. Build LangGraph workflow
    4. Start interactive chat loop
    """
    
    # Print banner
    print_banner()
    
    # Check setup
    print("🔍 Checking setup...")
    if not check_setup():
        sys.exit(1)
    print("✅ Setup looks good!")
    
    # Initialize RAG Engine
    print("\n" + "=" * 60)
    print("⚙️  INITIALIZING SYSTEM")
    print("=" * 60)
    
    rag_engine = RAGEngine()
    rag_engine.setup()  # Load/create vector store
    
    # Build LangGraph workflow
    support_graph = CustomerSupportGraph(rag_engine)
    
    # Print help
    print_help()
    
    # ============================================================
    # INTERACTIVE CHAT LOOP
    # ============================================================
    print("💡 System ready! Ask your questions below.")
    print("   (Type 'quit' to exit, 'help' for commands)")
    print()
    
    conversation_count = 0
    
    while True:
        try:
            # Get user input
            user_input = input("🧑 Customer: ").strip()
            
            # Handle empty input
            if not user_input:
                print("   Please type a question...")
                continue
            
            # Handle commands
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\n👋 Thank you for using our support system. Goodbye!")
                break
            
            elif user_input.lower() == "help":
                print_help()
                continue
            
            elif user_input.lower() == "reload":
                print("\n🔄 Reloading documents...")
                rag_engine.setup(force_reload=True)
                support_graph = CustomerSupportGraph(rag_engine)
                print("✅ System reloaded!")
                continue
            
            # Process the query through LangGraph
            conversation_count += 1
            print(f"\n[Query #{conversation_count}]")
            
            # Run through the graph workflow
            result = support_graph.process_query(user_input)
            
            # Display the result
            display_result(result)
            
            # Ask if they need more help
            print("💬 Is there anything else I can help you with?")
            print()
        
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            break
        
        except Exception as e:
            print(f"\n❌ An error occurred: {str(e)}")
            print("   Please try again or type 'quit' to exit.")


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == "__main__":
    main()
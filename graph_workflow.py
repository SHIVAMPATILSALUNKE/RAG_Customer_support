# graph_workflow.py
# This file implements the LangGraph workflow
# LangGraph = System to define a FLOW of operations as a GRAPH
# 
# Our graph has these nodes:
# [START] → [retrieve_context] → [generate_response] → [check_escalation] → [END]
#
# Think of it like a flowchart:
# Start → Search Knowledge Base → Generate Answer → Check if needs human → Done

from typing import TypedDict, List, Optional, Dict, Any
from langgraph.graph import StateGraph, END, START
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from config import GROQ_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from hitl_module import HITLModule


# ============================================================
# STATE DEFINITION
# ============================================================
class GraphState(TypedDict):
    """
    The STATE is the data that flows between nodes in our graph.
    
    Think of it like a "package" that gets passed from one step to the next.
    Each step reads from it and writes to it.
    
    Example flow:
    - User types question → query is added to state
    - Retrieval node → context is added to state  
    - LLM node → ai_response is added to state
    - HITL node → final_response is added to state
    """
    
    # Input
    query: str                          # User's question
    
    # After retrieval
    context: str                        # Retrieved text from knowledge base
    context_found: bool                 # Did we find relevant content?
    sources: List[Dict]                 # Source chunks that were retrieved
    
    # After LLM processing
    ai_response: str                    # AI's generated answer
    
    # After HITL check
    final_response: str                 # Final answer (AI or Human)
    handled_by: str                     # "ai_assistant" or "human_agent"
    escalated: bool                     # Was it escalated?
    escalation_reason: Optional[str]    # Why was it escalated?
    
    # Error handling
    error: Optional[str]                # Any error that occurred
    
    # Routing
    should_escalate: bool               # Flag for routing decision


# ============================================================
# NODE: RETRIEVE CONTEXT
# ============================================================
def retrieve_context_node(state: GraphState, rag_engine) -> GraphState:
    """
    NODE 1: Retrieve Context
    
    What this node does:
    1. Takes the user's query from state
    2. Searches the knowledge base
    3. Returns relevant chunks
    4. Updates state with context
    
    Input state:  {query: "How to get refund?"}
    Output state: {query: ..., context: "Refund policy...", context_found: True}
    """
    
    print("\n" + "🔷" * 20)
    print("📍 NODE 1: Retrieving Context from Knowledge Base")
    print("🔷" * 20)
    
    try:
        # Use RAG engine to retrieve relevant context
        retrieval_result = rag_engine.retrieve_context(state["query"])
        
        # Update state with retrieved information
        state["context"] = retrieval_result["context"]
        state["context_found"] = retrieval_result["found"]
        state["sources"] = retrieval_result["sources"]
        state["error"] = None
        
        if retrieval_result["found"]:
            print(f"\n✅ Context retrieved successfully!")
            print(f"   Context preview: {retrieval_result['context'][:150]}...")
        else:
            print(f"\n⚠️  No relevant context found in knowledge base")
    
    except Exception as e:
        print(f"\n❌ Error during retrieval: {str(e)}")
        state["context"] = ""
        state["context_found"] = False
        state["sources"] = []
        state["error"] = str(e)
    
    return state


# ============================================================
# NODE: GENERATE RESPONSE
# ============================================================
def generate_response_node(state: GraphState, llm) -> GraphState:
    """
    NODE 2: Generate Response using LLM
    
    What this node does:
    1. Takes the context and query from state
    2. Creates a prompt for the AI
    3. Sends to Groq LLM
    4. Gets AI response
    5. Updates state
    
    The PROMPT is crucial - it tells the AI:
    - What role to play (customer support agent)
    - What information it has (context from knowledge base)
    - What to do if it doesn't know (be honest)
    """
    
    print("\n" + "🔶" * 20)
    print("📍 NODE 2: Generating AI Response")
    print("🔶" * 20)
    
    try:
        # Build the prompt
        system_prompt = """You are a helpful customer support assistant for TechHelper Solutions.
        
Your job is to:
1. Answer customer questions based ONLY on the provided context
2. Be friendly, professional, and empathetic
3. If the context doesn't have the answer, say "I don't have specific information about that"
4. Keep answers concise but complete
5. Always offer additional help at the end

Important rules:
- Do NOT make up information
- Do NOT guess
- If unsure, acknowledge uncertainty honestly"""

        # Build user message with context
        if state["context_found"] and state["context"]:
            user_message = f"""Customer Question: {state['query']}

Relevant Information from Knowledge Base:
{state['context']}

Please provide a helpful response based on the above information."""
        else:
            user_message = f"""Customer Question: {state['query']}

Note: I could not find specific information about this in our knowledge base.
Please provide the best response you can, and acknowledge if you don't have the information."""
        
        print(f"\n📤 Sending to LLM: {LLM_MODEL}")
        
        # Call the LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ]
        
        response = llm.invoke(messages)
        ai_response = response.content
        
        state["ai_response"] = ai_response
        
        print(f"\n✅ AI Response generated!")
        print(f"   Preview: {ai_response[:150]}...")
    
    except Exception as e:
        print(f"\n❌ Error generating response: {str(e)}")
        state["ai_response"] = "I'm sorry, I'm having technical difficulties. Please try again later."
        state["error"] = str(e)
    
    return state


# ============================================================
# NODE: CHECK ESCALATION (HITL Decision)
# ============================================================
def check_escalation_node(state: GraphState, hitl_module: HITLModule) -> GraphState:
    """
    NODE 3: Check if Escalation Needed (HITL Decision Point)
    
    What this node does:
    1. Analyzes the query and AI response
    2. Decides if human intervention is needed
    3. Sets should_escalate flag for routing
    
    This is a DECISION node - it determines the ROUTE.
    """
    
    print("\n" + "🔸" * 20)
    print("📍 NODE 3: Checking Escalation Requirement")
    print("🔸" * 20)
    
    from hitl_module import EscalationChecker
    
    checker = EscalationChecker()
    
    # Evaluate all escalation conditions
    escalation_decision = checker.evaluate(
        query=state["query"],
        ai_response=state["ai_response"],
        context_found=state["context_found"]
    )
    
    # Update state with routing decision
    state["should_escalate"] = escalation_decision["should_escalate"]
    
    if escalation_decision["should_escalate"]:
        state["escalation_reason"] = escalation_decision["reason"]
        print(f"\n🚨 ESCALATION NEEDED!")
        print(f"   Reason: {escalation_decision['reason']}")
        print(f"   → Routing to: Human Agent")
    else:
        state["escalation_reason"] = None
        print(f"\n✅ No escalation needed")
        print(f"   → Routing to: AI Response Output")
    
    return state


# ============================================================
# NODE: AI RESPONSE OUTPUT
# ============================================================
def ai_response_output_node(state: GraphState) -> GraphState:
    """
    NODE 4A: Output AI Response (Normal path)
    
    When no escalation needed, this node:
    1. Takes the AI response
    2. Sets it as the final response
    3. Marks as handled by AI
    """
    
    print("\n" + "✅" * 20)
    print("📍 NODE 4A: Finalizing AI Response")
    print("✅" * 20)
    
    state["final_response"] = state["ai_response"]
    state["handled_by"] = "ai_assistant"
    state["escalated"] = False
    
    print(f"\n✅ Response finalized - Handled by AI Assistant")
    
    return state


# ============================================================
# NODE: HUMAN AGENT ESCALATION
# ============================================================
def human_escalation_node(state: GraphState, hitl_module: HITLModule) -> GraphState:
    """
    NODE 4B: Human Escalation (Escalation path)
    
    When escalation is triggered, this node:
    1. Shows escalation information
    2. Simulates/requests human agent response
    3. Returns human response as final response
    """
    
    print("\n" + "🚨" * 20)
    print("📍 NODE 4B: Human Agent Escalation")
    print("🚨" * 20)
    
    # Get human agent response
    human_result = hitl_module.human_agent.handle_escalation(
        query=state["query"],
        reason=state["escalation_reason"],
        ai_context=state["context"]
    )
    
    # Update state with human response
    state["final_response"] = human_result["response"]
    state["handled_by"] = "human_agent"
    state["escalated"] = True
    
    return state


# ============================================================
# ROUTING FUNCTION
# ============================================================
def route_based_on_escalation(state: GraphState) -> str:
    """
    ROUTING FUNCTION: Decides which node to go to next.
    
    After checking escalation, we either:
    - Go to "ai_output" if no escalation needed
    - Go to "human_escalation" if escalation needed
    
    This is what makes LangGraph "intelligent" -
    it can take different paths based on conditions!
    
    Returns: Name of the next node to execute
    """
    
    if state.get("should_escalate", False):
        print("\n🔀 ROUTING → Human Escalation Path")
        return "human_escalation"  # Route to human
    else:
        print("\n🔀 ROUTING → AI Response Path")
        return "ai_output"  # Route to AI output


# ============================================================
# MAIN GRAPH BUILDER
# ============================================================
class CustomerSupportGraph:
    """
    Main class that builds and runs the LangGraph workflow.
    
    The graph looks like this:
    
    START
      ↓
    [retrieve_context] → Gets relevant information
      ↓
    [generate_response] → AI creates answer
      ↓
    [check_escalation] → Decides routing
      ↓                ↓
    [ai_output]    [human_escalation]  ← Conditional routing
      ↓                ↓
     END              END
    """
    
    def __init__(self, rag_engine):
        print("\n🔧 Building LangGraph Workflow...")
        
        self.rag_engine = rag_engine
        self.hitl_module = HITLModule()
        
        # Initialize LLM
        print(f"   Loading LLM: {LLM_MODEL}")
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE
        )
        
        # Build the graph
        self.graph = self._build_graph()
        
        print("✅ LangGraph Workflow built successfully!")
    
    def _build_graph(self):
        """
        Build the LangGraph workflow.
        
        Steps:
        1. Create a StateGraph with our state schema
        2. Add nodes (processing steps)
        3. Add edges (connections between steps)
        4. Add conditional edges (routing logic)
        5. Compile the graph
        """
        
        # Step 1: Create graph with state schema
        workflow = StateGraph(GraphState)
        
        # Step 2: Add nodes
        # Each node is a function that processes the state
        # We use lambda to pass additional arguments (rag_engine, llm, etc.)
        
        # Node: Retrieve context from knowledge base
        workflow.add_node(
            "retrieve_context",
            lambda state: retrieve_context_node(state, self.rag_engine)
        )
        
        # Node: Generate AI response
        workflow.add_node(
            "generate_response",
            lambda state: generate_response_node(state, self.llm)
        )
        
        # Node: Check if escalation needed
        workflow.add_node(
            "check_escalation",
            lambda state: check_escalation_node(state, self.hitl_module)
        )
        
        # Node: Output AI response (normal path)
        workflow.add_node(
            "ai_output",
            ai_response_output_node
        )
        
        # Node: Human escalation (escalation path)
        workflow.add_node(
            "human_escalation",
            lambda state: human_escalation_node(state, self.hitl_module)
        )
        
        # Step 3: Add regular edges (always go from A to B)
        workflow.add_edge(START, "retrieve_context")          # Start → Retrieve
        workflow.add_edge("retrieve_context", "generate_response")  # Retrieve → Generate
        workflow.add_edge("generate_response", "check_escalation")  # Generate → Check
        
        # Step 4: Add conditional edge (routing based on state)
        # After check_escalation, route to EITHER ai_output OR human_escalation
        workflow.add_conditional_edges(
            "check_escalation",              # From this node
            route_based_on_escalation,       # Use this function to decide
            {
                "ai_output": "ai_output",           # If returns "ai_output" → go to ai_output node
                "human_escalation": "human_escalation"  # If returns "human_escalation" → go there
            }
        )
        
        # Step 5: Both paths lead to END
        workflow.add_edge("ai_output", END)
        workflow.add_edge("human_escalation", END)
        
        # Compile the graph (makes it executable)
        return workflow.compile()
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process a user query through the entire workflow.
        
        Input:  User's question (string)
        Output: Complete result dictionary
        """
        
        print("\n" + "=" * 60)
        print(f"💬 Processing Query: '{user_query}'")
        print("=" * 60)
        
        # Initialize the state
        initial_state = GraphState(
            query=user_query,
            context="",
            context_found=False,
            sources=[],
            ai_response="",
            final_response="",
            handled_by="",
            escalated=False,
            escalation_reason=None,
            error=None,
            should_escalate=False
        )
        
        # Run the graph
        # The graph will execute each node in order
        final_state = self.graph.invoke(initial_state)
        
        return final_state
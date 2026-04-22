# hitl_module.py
# HITL = Human In The Loop
# This module decides WHEN and HOW to involve a human agent

from typing import Dict, Any
from config import ESCALATION_KEYWORDS, UNCERTAINTY_PHRASES


# ============================================================
# ESCALATION CHECKER
# ============================================================
class EscalationChecker:
    """
    Determines if a query needs human intervention.
    
    Simple explanation:
    - Some questions are too complex for AI
    - Some customers are angry and need human empathy
    - Some situations are legally sensitive
    - In these cases, we "escalate" to a human agent
    
    When we escalate:
    1. Customer uses angry/urgent language
    2. AI response shows uncertainty
    3. Query is about legal/complex issues
    4. No relevant information found in knowledge base
    """
    
    def check_escalation_keywords(self, text: str) -> Dict[str, Any]:
        """
        Check if the text contains escalation keywords.
        
        Input:  Text (query or response)
        Output: Dictionary with escalation decision and reason
        """
        text_lower = text.lower()
        
        found_keywords = []
        for keyword in ESCALATION_KEYWORDS:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        if found_keywords:
            return {
                "should_escalate": True,
                "reason": f"Sensitive keywords detected: {', '.join(found_keywords)}",
                "trigger_type": "keyword_detection"
            }
        
        return {"should_escalate": False}
    
    def check_ai_uncertainty(self, ai_response: str) -> Dict[str, Any]:
        """
        Check if AI response shows uncertainty.
        
        If AI says "I don't know" or "I'm not sure",
        it means we should get a human to help.
        """
        response_lower = ai_response.lower()
        
        for phrase in UNCERTAINTY_PHRASES:
            if phrase in response_lower:
                return {
                    "should_escalate": True,
                    "reason": f"AI uncertainty detected: '{phrase}'",
                    "trigger_type": "ai_uncertainty"
                }
        
        return {"should_escalate": False}
    
    def check_no_context(self, context_found: bool) -> Dict[str, Any]:
        """
        Check if no relevant context was found.
        
        If we can't find any relevant information in our knowledge base,
        a human agent with more knowledge should handle it.
        """
        if not context_found:
            return {
                "should_escalate": True,
                "reason": "No relevant information found in knowledge base",
                "trigger_type": "no_context"
            }
        
        return {"should_escalate": False}
    
    def evaluate(self, query: str, ai_response: str, context_found: bool) -> Dict[str, Any]:
        """
        Main evaluation method - combines all checks.
        
        Checks in order:
        1. Emergency/angry keywords in query
        2. No context found
        3. AI is uncertain in response
        
        Input:  query (str), ai_response (str), context_found (bool)
        Output: Final escalation decision
        """
        
        # CHECK 1: Escalation keywords in query
        keyword_check = self.check_escalation_keywords(query)
        if keyword_check["should_escalate"]:
            return keyword_check
        
        # CHECK 2: No context found
        context_check = self.check_no_context(context_found)
        if context_check["should_escalate"]:
            return context_check
        
        # CHECK 3: AI uncertainty in response
        uncertainty_check = self.check_ai_uncertainty(ai_response)
        if uncertainty_check["should_escalate"]:
            return uncertainty_check
        
        # All checks passed - no escalation needed
        return {
            "should_escalate": False,
            "reason": "Query handled successfully by AI",
            "trigger_type": "none"
        }


# ============================================================
# HUMAN AGENT SIMULATOR
# ============================================================
class HumanAgentInterface:
    """
    Simulates a human agent responding to escalated queries.
    
    In a real system, this would:
    - Send the query to a help desk system (like Zendesk)
    - Notify a human agent via email/slack
    - Wait for human response
    - Return the human's response
    
    In our simulation:
    - We show the escalation to the user in CMD
    - We ask for a "human agent response" to be typed
    - This demonstrates the HITL concept
    """
    
    def handle_escalation(self, query: str, reason: str, ai_context: str) -> Dict[str, Any]:
        """
        Handle an escalated query.
        
        Shows escalation info and simulates human agent response.
        """
        print("\n" + "=" * 60)
        print("🚨 ESCALATION TRIGGERED - HUMAN AGENT REQUIRED")
        print("=" * 60)
        print(f"\n📋 ESCALATION DETAILS:")
        print(f"   Customer Query: {query}")
        print(f"   Escalation Reason: {reason}")
        print(f"\n📝 AI-Retrieved Context (for agent reference):")
        
        if ai_context:
            # Show first 300 characters of context
            preview = ai_context[:300] + "..." if len(ai_context) > 300 else ai_context
            print(f"   {preview}")
        else:
            print("   No context available from knowledge base.")
        
        print("\n" + "-" * 60)
        print("👤 HUMAN AGENT CONSOLE")
        print("-" * 60)
        print("A human agent would normally respond here.")
        print("For simulation, please type the agent response below:")
        print("(Type 'standard' for a standard escalation response)")
        print()
        
        # Get human agent input
        human_response = input("Agent Response: ").strip()
        
        # If agent types 'standard', use a default response
        if human_response.lower() == "standard" or not human_response:
            human_response = (
                "Thank you for contacting us. I'm a customer support agent "
                "and I've been assigned to help you with your concern. "
                "I understand this is important to you, and I'll personally "
                "ensure your issue is resolved. Could you please provide "
                "your account number or order ID so I can look into this immediately?"
            )
        
        print(f"\n✅ Human agent response recorded.")
        
        return {
            "response": human_response,
            "handled_by": "human_agent",
            "escalation_reason": reason,
            "timestamp": self._get_timestamp()
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# HITL MODULE - Main Class
# ============================================================
class HITLModule:
    """
    Complete Human-in-the-Loop Module.
    
    Combines EscalationChecker + HumanAgentInterface.
    
    Usage:
        hitl = HITLModule()
        result = hitl.process(query, ai_response, context_found)
    """
    
    def __init__(self):
        self.escalation_checker = EscalationChecker()
        self.human_agent = HumanAgentInterface()
    
    def process(self, query: str, ai_response: str, 
                context_found: bool, context: str = "") -> Dict[str, Any]:
        """
        Main HITL processing method.
        
        Step 1: Check if escalation is needed
        Step 2: If yes, route to human agent
        Step 3: If no, return AI response as is
        
        Returns final response (either from AI or human)
        """
        
        # Step 1: Check escalation
        escalation_decision = self.escalation_checker.evaluate(
            query=query,
            ai_response=ai_response,
            context_found=context_found
        )
        
        # Step 2: Route based on decision
        if escalation_decision["should_escalate"]:
            # Route to human agent
            human_result = self.human_agent.handle_escalation(
                query=query,
                reason=escalation_decision["reason"],
                ai_context=context
            )
            
            return {
                "final_response": human_result["response"],
                "handled_by": "human_agent",
                "escalated": True,
                "escalation_reason": escalation_decision["reason"],
                "trigger_type": escalation_decision["trigger_type"]
            }
        
        else:
            # No escalation - return AI response
            return {
                "final_response": ai_response,
                "handled_by": "ai_assistant",
                "escalated": False,
                "escalation_reason": None,
                "trigger_type": "none"
            }
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from app.config import settings
from app.models import SessionState, IntelligenceData
from app.memory import memory
from app.detection.scam_detector import detector
from app.extraction.intelligence import extractor
from app.agent.persona import get_persona_context
from app.agent.prompts import get_agent_reply_prompt
from app.callback.guvi_callback import send_callback


class AgentState(TypedDict):
    """State for LangGraph agent."""
    session_id: str
    user_message: str
    scam_detected: bool
    scam_score: float
    agent_reply: str
    intelligence: IntelligenceData
    should_continue: bool
    callback_sent: bool


class HoneypotAgent:
    """LangGraph-based honeypot agent."""
    
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.model_name,
            temperature=0.7,
            groq_api_key=settings.groq_api_key
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph state machine."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("detect", self._detect_scam)
        workflow.add_node("engage", self._generate_reply)
        workflow.add_node("extract", self._extract_intelligence)
        workflow.add_node("decide", self._decide_next_action)
        workflow.add_node("callback", self._send_callback)
        
        # Define edges
        workflow.set_entry_point("detect")
        
        workflow.add_conditional_edges(
            "detect",
            self._route_after_detection,
            {
                "engage": "engage",
                "passthrough": END
            }
        )
        
        workflow.add_edge("engage", "extract")
        workflow.add_edge("extract", "decide")
        
        workflow.add_conditional_edges(
            "decide",
            self._route_after_decision,
            {
                "callback": "callback",
                "continue": END
            }
        )
        
        workflow.add_edge("callback", END)
        
        return workflow.compile()
    
    def _detect_scam(self, state: AgentState) -> AgentState:
        """Node: Detect if message is a scam."""
        is_scam, score = detector.detect(state["user_message"])
        
        state["scam_detected"] = is_scam
        state["scam_score"] = score
        
        # Update memory
        if is_scam:
            memory.mark_scam_detected(state["session_id"], score)
        
        return state
    
    def _generate_reply(self, state: AgentState) -> AgentState:
        """Node: Generate agent reply using persona."""
        session = memory.get_session(state["session_id"])
        
        # Build conversation history
        history = "\n".join([
            f"{msg.role}: {msg.content}" 
            for msg in session.conversationHistory[-5:]  # Last 5 messages
        ])
        
        # Generate reply
        prompt = get_agent_reply_prompt()
        chain = prompt | self.llm
        
        response = chain.invoke({
            "persona": get_persona_context(),
            "history": history,
            "user_message": state["user_message"]
        })
        
        state["agent_reply"] = response.content
        
        return state
    
    def _extract_intelligence(self, state: AgentState) -> AgentState:
        """Node: Extract intelligence from user message."""
        intelligence = extractor.extract(state["user_message"])
        state["intelligence"] = intelligence
        
        # Update memory
        memory.add_intelligence(state["session_id"], intelligence)
        
        return state
    
    def _decide_next_action(self, state: AgentState) -> AgentState:
        """Node: Decide whether to continue or send callback."""
        session = memory.get_session(state["session_id"])
        
        # Check stopping conditions
        intelligence_count = memory.get_intelligence_count(state["session_id"])
        turn_count = session.turnCount
        
        # Stop if:
        # 1. Sufficient intelligence gathered
        # 2. Max turns reached
        # 3. Callback already sent
        should_stop = (
            intelligence_count >= settings.intelligence_sufficiency_threshold or
            turn_count >= settings.max_turns or
            session.callbackSent
        )
        
        state["should_continue"] = not should_stop
        
        return state
    
    def _send_callback(self, state: AgentState) -> AgentState:
        """Node: Send final callback to GUVI."""
        session = memory.get_session(state["session_id"])
        
        if not session.callbackSent and session.scamDetected:
            success = send_callback(session)
            if success:
                memory.mark_callback_sent(state["session_id"])
                state["callback_sent"] = True
        
        return state
    
    def _route_after_detection(self, state: AgentState) -> str:
        """Route after detection: engage if scam, else passthrough."""
        if state["scam_detected"]:
            return "engage"
        else:
            # Not a scam - generate neutral reply
            state["agent_reply"] = "I'm not sure I understand. Could you clarify?"
            return "passthrough"
    
    def _route_after_decision(self, state: AgentState) -> str:
        """Route after decision: callback if should stop, else continue."""
        if state["should_continue"]:
            return "continue"
        else:
            return "callback"
    
    def process_message(self, session_id: str, user_message: str) -> str:
        """
        Process incoming message through agent graph.
        
        Returns:
            str: Agent reply
        """
        # Initialize state
        initial_state: AgentState = {
            "session_id": session_id,
            "user_message": user_message,
            "scam_detected": False,
            "scam_score": 0.0,
            "agent_reply": "",
            "intelligence": IntelligenceData(),
            "should_continue": True,
            "callback_sent": False
        }
        
        # Run graph
        final_state = self.graph.invoke(initial_state)
        
        return final_state["agent_reply"]


# Global agent instance
agent = HoneypotAgent()

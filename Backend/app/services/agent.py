from typing import TypedDict, Annotated, Sequence, List
import operator
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from app.services.rag import RAGService
from app.services.hallucination import hallucination_reducer
from app.core.config import get_settings

settings = get_settings()

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    context: str
    answer: str
    reasoning: str
    sources: List[str]
    confidence: float

class RAGAgent:
    def __init__(self):
        self.workflow = StateGraph(AgentState)
        self.llm = None  # Lazy loading
        
        # Define Nodes
        self.workflow.add_node("retrieve", self.retrieve_node)
        self.workflow.add_node("generate", self.generate_node)
        self.workflow.add_node("validate", self.validate_node)  # New validation node
        
        # Define Edges
        self.workflow.set_entry_point("retrieve")
        self.workflow.add_edge("retrieve", "generate")
        self.workflow.add_edge("generate", "validate")  # Add validation step
        self.workflow.add_edge("validate", END)
        
        self.app = self.workflow.compile()
    
    def _get_llm(self):
        """Lazy load the LLM only when needed"""
        if self.llm is None:
            # Use the global get_llm function to ensure consistency
            # This uses the native HuggingFace InferenceClient which works with free tier
            self.llm = get_llm()
            
            if self.llm is None:
                self.llm = "mock"
                
        return self.llm

    async def retrieve_node(self, state: AgentState):
        last_message = state["messages"][-1]
        query = last_message.content
        
        try:
            # Use RAG Service to retrieve documents
            results = await RAGService.retrieve(query)
            
            # Format context from ONLY the most relevant chunks
            documents = results.get('documents', [[]])[0]
            
            # Limit context to prevent dumping entire documents
            MAX_CONTEXT_LENGTH = 1500  # characters
            context_parts = []
            current_length = 0
            
            for doc in documents:
                if current_length + len(doc) <= MAX_CONTEXT_LENGTH:
                    context_parts.append(doc)
                    current_length += len(doc)
                else:
                    # Add truncated version
                    remaining = MAX_CONTEXT_LENGTH - current_length
                    if remaining > 100:
                        context_parts.append(doc[:remaining] + "...")
                    break
            
            context = "\n\n".join(context_parts) if context_parts else ""
            
            print(f"📝 Context length: {len(context)} chars from {len(documents)} chunks")
            
            return {"context": context, "sources": documents}
        except Exception as e:
            print(f"⚠️  Retrieval error: {e}")
            return {"context": "", "sources": []}

    async def generate_node(self, state: AgentState):
        context = state["context"]
        messages = state["messages"]
        query = messages[-1].content
        sources = state.get("sources", [])
        
        # Get LLM (lazy loaded)
        llm = self._get_llm()
        
        # Handle no context case
        if not sources or not context:
            return {
                "answer": "I don't have enough information in my knowledge base to answer that question. Please upload relevant documents.",
                "reasoning": "No context available - cannot provide grounded answer."
            }
        
        # REAL RAG: LLM must interpret and synthesize, not just return text
        try:
            # Production-grade RAG prompt with strict instructions
            rag_prompt = f"""You are an AI assistant in a Retrieval-Augmented Generation (RAG) system.

Your task is to INTERPRET and ANSWER the user's question using the provided context.

⚠️ CRITICAL RULES:
1. DO NOT return the context verbatim
2. You MUST interpret, reason, and synthesize an answer
3. Answer in natural, conversational language
4. Be concise (2-4 sentences)
5. If the context doesn't contain the answer, say "The provided documents don't contain information about [topic]"

CONTEXT (Retrieved from documents):
{context}

USER QUESTION:
{query}

YOUR INSTRUCTIONS:
- Read and understand the context above
- Extract the key information relevant to the question
- Formulate a clear, natural answer
- DO NOT just copy-paste the context

ANSWER (in natural language):"""

            # Call LLM with proper config for generation
            response = llm.chat_completion(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant in a RAG system. Your job is to interpret retrieved documents and answer questions naturally, NOT to copy text verbatim."
                    },
                    {
                        "role": "user",
                        "content": rag_prompt
                    }
                ],
                model="Qwen/Qwen2.5-7B-Instruct",
                max_tokens=200,
                temperature=0.3  # Low temperature for factual accuracy
            )
            
            answer = response.choices[0].message.content.strip()
            
            # Validation: Ensure LLM actually generated, not just copied
            VERBATIM_THRESHOLD = 0.7  # If 70%+ of answer is in context, it's verbatim
            
            # Check if answer is too similar to raw context
            answer_words = set(answer.lower().split())
            context_words = set(context.lower().split())
            overlap = len(answer_words & context_words) / len(answer_words) if answer_words else 0
            
            if overlap > VERBATIM_THRESHOLD:
                # LLM failed to generate properly, force regeneration
                print(f"⚠️ LLM returned verbatim text ({overlap:.0%} overlap). Regenerating...")
                
                # Try again with even stricter prompt
                retry_prompt = f"""The user asked: "{query}"

I have this information from documents:
{context[:500]}...

Explain the answer to their question in YOUR OWN WORDS as if you're teaching them. Be conversational and clear. Maximum 3 sentences."""

                response = llm.chat_completion(
                    messages=[{"role": "user", "content": retry_prompt}],
                    model="Qwen/Qwen2.5-7B-Instruct",
                    max_tokens=150,
                    temperature=0.5
                )
                answer = response.choices[0].message.content.strip()
            
            # Check if answer is meaningful
            if len(answer) < 20 or answer.lower().startswith("based on"):
                reasoning = "LLM generated answer (needs improvement)"
            else:
                reasoning = f"Generated interpretive answer from {len(sources)} relevant chunks"
            
            return {
                "answer": answer,
                "reasoning": reasoning
            }
            
        except Exception as llm_error:
            print(f"⚠️ LLM generation error: {llm_error}")
            # Instead of returning raw context, provide a structured fallback
            return {
                "answer": f"I found relevant information in your documents:\n\n{context[:400]}...\n\n(Note: Full LLM processing unavailable)",
                "reasoning": f"Retrieval successful, LLM generation failed: {str(llm_error)[:100]}"
            }
    
    async def validate_node(self, state: AgentState):
        """Validate the generated answer against sources to reduce hallucinations"""
        answer = state["answer"]
        sources = state.get("sources", [])
        query = state["messages"][-1].content
        
        # Apply hallucination reduction
        validated_answer, validation_metadata = hallucination_reducer.validate_answer(
            answer, sources, query
        )
        
        # Update reasoning with validation info
        original_reasoning = state.get("reasoning", "")
        validation_info = f"\n\n🔍 Validation: Confidence={validation_metadata.get('confidence', 0.0):.2f}"
        
        if validation_metadata.get("validation_applied"):
            validation_info += f", Modified={validation_metadata['reason']}"
        
        updated_reasoning = original_reasoning + validation_info
        
        print(f"✅ Answer validated. Confidence: {validation_metadata.get('confidence', 0.0):.2f}")
        
        return {
            "answer": validated_answer,
            "reasoning": updated_reasoning,
            "confidence": validation_metadata.get('confidence', 0.0),
            "messages": [AIMessage(content=validated_answer)]
        }
    
    async def chat(self, message: str, initial_confidence: float = 0.0):
        """Simple chat interface that wraps the graph execution"""
        inputs = {
            "messages": [HumanMessage(content=message)],
            "context": "",
            "answer": "",
            "reasoning": "",
            "sources": [],
            "confidence": initial_confidence
        }
        
        # Run asynchronously
        result = await self.app.ainvoke(inputs)
        
        return {
            "response": result.get("answer", ""),
            "reasoning": result.get("reasoning"),
            "sources": result.get("sources", []),
            "confidence": result.get("confidence", 0.0)
        }

agent_service = RAGAgent()

# Global cache for LLM instance
_cached_llm = None

def get_llm():
    """Get the LLM instance using native HuggingFace InferenceClient"""
    global _cached_llm
    
    if _cached_llm is not None:
        return _cached_llm
        
    try:
        if not settings.HUGGINGFACE_API_TOKEN:
            print("⚠️ HUGGINGFACE_API_TOKEN not found in settings")
            return None
        
        # Use native HuggingFace InferenceClient (FREE TIER!)
        from huggingface_hub import InferenceClient
        
        client = InferenceClient(
            token=settings.HUGGINGFACE_API_TOKEN
        )
        
        _cached_llm = client
        print(f"✅ Loaded HuggingFace InferenceClient (native, free tier)")
        return client
    except Exception as e:
        print(f"⚠️ Could not load LLM: {e}")
        return None


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.agent import agent_service, get_llm
from langchain_core.messages import HumanMessage
from app.api.auth import oauth2_scheme

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    response: str
    reasoning: Optional[str] = None
    sources: Optional[List[str]] = []
    confidence: Optional[float] = 0.0

@router.post("/message", response_model=ChatResponse)
async def chat_message(request: ChatRequest):
    """RAG-based chat using uploaded documents"""
    result = await agent_service.chat(request.message, initial_confidence=0.0)
    return ChatResponse(
        response=result.get("response", ""),
        reasoning=result.get("reasoning"),
        sources=result.get("sources", []),
        confidence=result.get("confidence", 0.0)
    )

@router.post("/llm", response_model=ChatResponse)
async def chat_llm_only(request: ChatRequest):
    """Direct LLM chat without RAG - for general questions"""
    try:
        llm = get_llm()
        if llm is None:
            # Mock response when LLM not configured
            return ChatResponse(
                response=f"I'm in mock mode. Your question was: '{request.message}'\n\nTo enable real AI responses, please:\n1. Go to https://huggingface.co/settings/tokens\n2. Create a token with 'Make calls to Inference API' permission\n3. Update HUGGINGFACE_API_TOKEN in your .env file",
                reasoning="Mock LLM mode - Token not configured",
                sources=[],
                confidence=0.5
            )
        
        # Use native HuggingFace InferenceClient
        try:
            response = llm.chat_completion(
                messages=[
                    {
                        "role": "user",
                        "content": request.message
                    }
                ],
                model="Qwen/Qwen2.5-7B-Instruct",  # Free tier model
                max_tokens=512
            )
            response_text = response.choices[0].message.content
            
            return ChatResponse(
                response=response_text,
                reasoning="Direct LLM response using HF Inference (no document context)",
                sources=[],
                confidence=1.0
            )
        except Exception as llm_error:
            # Fallback to intelligent mock response
            error_str = str(llm_error)
            if "403" in error_str or "permission" in error_str.lower():
                return ChatResponse(
                    response=f"Your HuggingFace token doesn't have the required permissions.\n\nQuestion: {request.message}\n\nTo fix:\n1. Go to https://huggingface.co/settings/tokens\n2. Create a new token\n3. Enable 'Make calls to serverless Inference API'\n4. Update HUGGINGFACE_API_TOKEN in .env",
                    reasoning="Permission Error - Token needs Inference API access",
                    sources=[],
                    confidence=0.3
                )
            else:
                raise llm_error
                
    except Exception as e:
        import traceback
        error_msg = f"{str(e)} | Type: {type(e).__name__}"
        print(f"❌ LLM Error: {error_msg}")
        traceback.print_exc()
        
        return ChatResponse(
            response=f"I encountered an error: {error_msg}\n\nPlease use RAG mode or check your configuration.",
            reasoning=f"Error: {error_msg}",
            sources=[],
            confidence=0.0
        )


"""
Hallucination Reduction Service

This module implements multiple strategies to reduce hallucinations in RAG responses:
1. Source Verification - Ensure responses are grounded in retrieved context
2. Confidence Scoring - Measure how well the response is supported by sources
3. Answer Validation - Check if the answer can be justified by the sources
4. Explicit Uncertainty - Handle cases where context is insufficient
"""

from typing import List, Dict, Tuple
import re


class HallucinationReducer:
    """Service for reducing hallucinations in RAG responses"""
    
    @staticmethod
    def calculate_confidence(answer: str, sources: List[str]) -> float:
        """
        Calculate confidence score based on overlap between answer and sources.
        
        Args:
            answer: Generated answer
            sources: List of source documents
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        if not sources or not answer:
            return 0.0
        
        # Tokenize answer and sources
        answer_tokens = set(HallucinationReducer._tokenize(answer.lower()))
        
        # Calculate overlap with each source
        max_overlap = 0.0
        for source in sources:
            source_tokens = set(HallucinationReducer._tokenize(source.lower()))
            if not source_tokens:
                continue
            
            overlap = len(answer_tokens & source_tokens) / len(answer_tokens)
            max_overlap = max(max_overlap, overlap)
        
        return min(max_overlap, 1.0)
    
    @staticmethod
    def verify_grounding(answer: str, sources: List[str]) -> Dict[str, any]:
        """
        Verify if the answer is grounded in the provided sources.
        
        Args:
            answer: Generated answer
            sources: List of source documents
            
        Returns:
            Dictionary with verification results
        """
        confidence = HallucinationReducer.calculate_confidence(answer, sources)
        
        # Check for hedging language indicating uncertainty
        uncertainty_phrases = [
            "i don't know",
            "i'm not sure",
            "based on the context",
            "according to the documents",
            "the sources suggest",
            "it appears that",
            "the information indicates"
        ]
        
        has_hedging = any(phrase in answer.lower() for phrase in uncertainty_phrases)
        
        # Check if answer length is reasonable compared to context
        total_context_length = sum(len(s) for s in sources)
        is_reasonable_length = len(answer) <= total_context_length * 2
        
        return {
            "is_grounded": confidence > 0.3,
            "confidence": confidence,
            "has_uncertainty_language": has_hedging,
            "is_reasonable_length": is_reasonable_length,
            "recommendation": HallucinationReducer._get_recommendation(
                confidence, has_hedging, is_reasonable_length, sources
            )
        }
    
    @staticmethod
    def validate_answer(answer: str, sources: List[str], query: str) -> Tuple[str, Dict]:
        """
        Validate and potentially modify the answer to reduce hallucinations.
        
        Args:
            answer: Generated answer
            sources: List of source documents
            query: User's original query
            
        Returns:
            Tuple of (validated_answer, validation_metadata)
        """
        if not sources:
            # No sources available - force explicit uncertainty
            validated_answer = (
                f"I don't have enough information in my knowledge base to answer that question. "
                f"Please upload relevant documents or rephrase your question."
            )
            return validated_answer, {
                "validation_applied": True,
                "reason": "no_sources",
                "confidence": 0.0
            }
        
        verification = HallucinationReducer.verify_grounding(answer, sources)
        
        # Low confidence - modify response
        if verification["confidence"] < 0.2:
            validated_answer = (
                f"Based on the available documents, I cannot provide a confident answer to your question. "
                f"The information in my knowledge base may not be sufficient for this query."
            )
            return validated_answer, {
                "validation_applied": True,
                "reason": "low_confidence",
                "original_confidence": verification["confidence"]
            }
        
        # Medium confidence - add hedging if not present
        elif verification["confidence"] < 0.4 and not verification["has_uncertainty_language"]:
            validated_answer = f"Based on the available context: {answer}"
            return validated_answer, {
                "validation_applied": True,
                "reason": "added_hedging",
                "original_confidence": verification["confidence"]
            }
        
        # High confidence - use as is
        else:
            return answer, {
                "validation_applied": False,
                "confidence": verification["confidence"],
                "grounding_check": verification
            }
    
    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple tokenization by splitting on non-alphanumeric characters"""
        return [token for token in re.split(r'\W+', text) if token and len(token) > 2]
    
    @staticmethod
    def _get_recommendation(confidence: float, has_hedging: bool, 
                           is_reasonable: bool, sources: List[str]) -> str:
        """Get recommendation for the response"""
        if not sources:
            return "NO_SOURCES"
        elif confidence < 0.2:
            return "REJECT"
        elif confidence < 0.4:
            if not has_hedging:
                return "ADD_HEDGING"
            return "ACCEPT_WITH_CAUTION"
        else:
            return "ACCEPT"


# Singleton instance
hallucination_reducer = HallucinationReducer()

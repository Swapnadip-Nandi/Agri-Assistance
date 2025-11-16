"""
Fact Checker Agent for AgriAssist

Validates agent responses using:
1. Citation Matching: Verify claims against knowledge base
2. Semantic Similarity: Check consistency with verified sources
3. Confidence Scoring: Rate reliability of information

Helps prevent hallucinations and ensures data accuracy.
"""

from typing import Dict, Any, List, Tuple
from sentence_transformers import SentenceTransformer
import numpy as np
from src.utils.vector_store import VectorStoreManager
from src.utils.callbacks import AgentCallback, EventType


class FactChecker:
    """
    Fact checking agent that validates responses against knowledge base.
    
    Uses hybrid validation:
    - Citation verification
    - Semantic similarity matching
    - Confidence scoring
    """
    
    def __init__(
        self,
        similarity_threshold: float = 0.7,
        min_citations: int = 1
    ):
        """
        Initialize fact checker.
        
        Args:
            similarity_threshold: Minimum similarity score for validation (0-1)
            min_citations: Minimum number of citations required
        """
        self.callback = AgentCallback()
        self.vector_store = VectorStoreManager()
        self.similarity_threshold = similarity_threshold
        self.min_citations = min_citations
        
        # Load embedding model
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        self.callback.log_event(
            EventType.AGENT_START,
            "fact_checker",
            {"status": "initialized", "threshold": similarity_threshold}
        )
    
    def extract_claims(self, response_text: str) -> List[str]:
        """
        Extract factual claims from agent response.
        
        Args:
            response_text: The agent's response text
            
        Returns:
            List of extracted claims
        """
        # Simple claim extraction by splitting on sentences
        # In production, use NLP for better claim extraction
        import re
        
        # Split on sentence endings
        sentences = re.split(r'[.!?]+', response_text)
        
        # Filter out short sentences and keep factual statements
        claims = []
        for sentence in sentences:
            sentence = sentence.strip()
            # Keep sentences with numbers, crop names, or recommendations
            if len(sentence) > 20 and (
                any(char.isdigit() for char in sentence) or
                any(keyword in sentence.lower() for keyword in 
                    ['should', 'recommend', 'suitable', 'required', 'optimal', 'apply'])
            ):
                claims.append(sentence)
        
        return claims[:10]  # Limit to top 10 claims
    
    def verify_claim_against_kb(
        self,
        claim: str,
        top_k: int = 3
    ) -> Dict[str, Any]:
        """
        Verify a single claim against knowledge base.
        
        Args:
            claim: The claim to verify
            top_k: Number of similar documents to retrieve
            
        Returns:
            Verification result with confidence score
        """
        # Retrieve similar documents
        retriever = self.vector_store.vector_store.as_retriever(
            search_kwargs={"k": top_k}
        )
        
        similar_docs = retriever.get_relevant_documents(claim)
        
        if not similar_docs:
            return {
                "claim": claim,
                "verified": False,
                "confidence": 0.0,
                "reason": "No supporting documents found",
                "supporting_docs": []
            }
        
        # Calculate semantic similarity
        claim_embedding = self.embedder.encode([claim])[0]
        
        similarities = []
        supporting_docs = []
        
        for doc in similar_docs:
            doc_embedding = self.embedder.encode([doc.page_content])[0]
            similarity = float(np.dot(claim_embedding, doc_embedding) / 
                             (np.linalg.norm(claim_embedding) * np.linalg.norm(doc_embedding)))
            
            similarities.append(similarity)
            supporting_docs.append({
                "content": doc.page_content[:200] + "...",
                "similarity": round(similarity, 3),
                "source": doc.metadata.get("source", "unknown"),
                "citation": doc.metadata.get("citation", "")
            })
        
        # Overall confidence is max similarity
        confidence = max(similarities) if similarities else 0.0
        verified = confidence >= self.similarity_threshold
        
        return {
            "claim": claim,
            "verified": verified,
            "confidence": round(confidence, 3),
            "reason": f"{'Verified' if verified else 'Unverified'} with {confidence:.1%} confidence",
            "supporting_docs": supporting_docs,
            "threshold": self.similarity_threshold
        }
    
    def check_citations(
        self,
        response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Check if response has adequate citations.
        
        Args:
            response: Agent response dictionary
            
        Returns:
            Citation validation result
        """
        citations = []
        
        # Extract citations from response
        if isinstance(response, dict):
            # Check for citations in various formats
            if "citations" in response:
                citations = response["citations"]
            elif "sources" in response:
                sources = response["sources"]
                if isinstance(sources, list):
                    citations = [s.get("citation", "") for s in sources if isinstance(s, dict)]
            elif "output" in response:
                # Look for URLs or citation patterns in output
                import re
                output = str(response["output"])
                url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
                citations = re.findall(url_pattern, output)
        
        citations = [c for c in citations if c]  # Remove empty strings
        
        has_adequate_citations = len(citations) >= self.min_citations
        
        return {
            "has_citations": len(citations) > 0,
            "citation_count": len(citations),
            "citations": citations,
            "adequate": has_adequate_citations,
            "min_required": self.min_citations,
            "status": "pass" if has_adequate_citations else "warning"
        }
    
    def validate_response(
        self,
        agent_id: str,
        response: Dict[str, Any],
        check_claims: bool = True,
        check_citations: bool = True
    ) -> Dict[str, Any]:
        """
        Validate complete agent response.
        
        Args:
            agent_id: ID of the agent that generated response
            response: The agent's response
            check_claims: Whether to verify claims against KB
            check_citations: Whether to check citation adequacy
            
        Returns:
            Complete validation report
        """
        self.callback.log_event(
            EventType.AGENT_START,
            "fact_checker",
            {"validating_agent": agent_id, "checks": {"claims": check_claims, "citations": check_citations}}
        )
        
        validation_report = {
            "agent_id": agent_id,
            "timestamp": self.callback._get_timestamp(),
            "checks_performed": []
        }
        
        # Extract response text
        response_text = ""
        if isinstance(response, dict):
            response_text = response.get("output", "") or response.get("answer", "")
        else:
            response_text = str(response)
        
        # Citation check
        if check_citations:
            citation_result = self.check_citations(response)
            validation_report["citation_check"] = citation_result
            validation_report["checks_performed"].append("citations")
            
            self.callback.log_event(
                EventType.VERIFICATION,
                "fact_checker",
                {
                    "check": "citations",
                    "result": citation_result["status"],
                    "count": citation_result["citation_count"]
                }
            )
        
        # Claim verification
        if check_claims and response_text:
            claims = self.extract_claims(response_text)
            
            claim_results = []
            for claim in claims[:5]:  # Limit to 5 claims to avoid quota
                result = self.verify_claim_against_kb(claim)
                claim_results.append(result)
            
            # Calculate overall verification score
            if claim_results:
                verified_count = sum(1 for r in claim_results if r["verified"])
                avg_confidence = sum(r["confidence"] for r in claim_results) / len(claim_results)
                
                validation_report["claim_check"] = {
                    "total_claims": len(claims),
                    "claims_verified": verified_count,
                    "claims_checked": len(claim_results),
                    "verification_rate": round(verified_count / len(claim_results), 2),
                    "average_confidence": round(avg_confidence, 3),
                    "threshold": self.similarity_threshold,
                    "status": "pass" if verified_count / len(claim_results) >= 0.5 else "warning",
                    "details": claim_results
                }
                validation_report["checks_performed"].append("claims")
                
                self.callback.log_event(
                    EventType.VERIFICATION,
                    "fact_checker",
                    {
                        "check": "claims",
                        "verified": f"{verified_count}/{len(claim_results)}",
                        "confidence": round(avg_confidence, 3)
                    }
                )
        
        # Overall assessment
        warnings = []
        if "citation_check" in validation_report:
            if not validation_report["citation_check"]["adequate"]:
                warnings.append("Insufficient citations")
        
        if "claim_check" in validation_report:
            if validation_report["claim_check"]["status"] == "warning":
                warnings.append("Low claim verification rate")
        
        validation_report["overall_assessment"] = {
            "status": "pass" if not warnings else "warning",
            "warnings": warnings,
            "recommendation": "Response validated" if not warnings else "Review response for accuracy"
        }
        
        self.callback.log_event(
            EventType.AGENT_END,
            "fact_checker",
            {
                "status": validation_report["overall_assessment"]["status"],
                "warnings": len(warnings)
            }
        )
        
        return validation_report
    
    def generate_fact_check_summary(
        self,
        validation_report: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable fact check summary.
        
        Args:
            validation_report: The validation report
            
        Returns:
            Formatted summary text
        """
        lines = [
            f"**Fact Check Report for {validation_report['agent_id']}**\n"
        ]
        
        # Citation summary
        if "citation_check" in validation_report:
            cit = validation_report["citation_check"]
            status_emoji = "✅" if cit["adequate"] else "⚠️"
            lines.append(f"{status_emoji} **Citations:** {cit['citation_count']} found (minimum {cit['min_required']})")
            if cit["citations"]:
                lines.append(f"   Sources: {', '.join(cit['citations'][:3])}")
        
        # Claim summary
        if "claim_check" in validation_report:
            clm = validation_report["claim_check"]
            status_emoji = "✅" if clm["status"] == "pass" else "⚠️"
            lines.append(f"{status_emoji} **Claims:** {clm['claims_verified']}/{clm['claims_checked']} verified ({clm['verification_rate']:.0%})")
            lines.append(f"   Average confidence: {clm['average_confidence']:.1%}")
        
        # Overall
        overall = validation_report["overall_assessment"]
        status_emoji = "✅" if overall["status"] == "pass" else "⚠️"
        lines.append(f"\n{status_emoji} **Overall:** {overall['recommendation']}")
        
        if overall["warnings"]:
            lines.append(f"   Warnings: {', '.join(overall['warnings'])}")
        
        return "\n".join(lines)


def create_fact_checker(**kwargs) -> FactChecker:
    """Factory function to create FactChecker."""
    return FactChecker(**kwargs)


if __name__ == "__main__":
    # Test fact checker
    print("🔍 Testing Fact Checker\n")
    
    checker = create_fact_checker(similarity_threshold=0.6)
    
    # Test response
    test_response = {
        "agent_id": "crop_agent",
        "output": "Rice is suitable for acidic soil with pH 5.5-7.0. The recommended NPK ratio is 60:30:30. Rice requires 120-150 days growing period.",
        "citations": ["https://www.iirr.org"]
    }
    
    report = checker.validate_response("crop_agent", test_response)
    
    print("Validation Report:")
    print(checker.generate_fact_check_summary(report))

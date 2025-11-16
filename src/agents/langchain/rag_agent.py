"""
RAG Retrieval Agent - Built with LangChain for document retrieval.
This is the LangChain-based agent integrated with Google ADK agents via LangGraph.
"""

from typing import List, Dict, Any, Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from src.utils.vector_store import get_vector_store
from src.utils.callbacks import get_callback, EventType


class RAGRetrievalAgent:
    """
    LangChain-based RAG agent for retrieving verified agricultural information.
    Integrates with Chroma vector store and Gemini LLM.
    """
    
    def __init__(
        self,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.1,
        top_k_results: int = 5
    ):
        self.agent_id = "rag_retrieval_agent"
        self.agent_name = "RAG Retrieval Agent (LangChain)"
        self.top_k_results = top_k_results
        
        # Initialize vector store
        self.vector_store = get_vector_store()
        
        # Initialize Gemini LLM via LangChain
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature
        )
        
        # Create retriever
        self.retriever = self.vector_store.vector_store.as_retriever(
            search_kwargs={"k": top_k_results}
        )
        
        # Create RAG prompt
        self.prompt = ChatPromptTemplate.from_template(
            """You are an agricultural expert assistant. Use the following retrieved context to answer the question.
If the context doesn't contain relevant information, say so clearly.
Always cite the sources provided in the context.

Context:
{context}

Question: {question}

Answer (with citations):"""
        )
        
        # Create RAG chain
        def format_docs(docs: List[Document]) -> str:
            formatted = []
            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get('source', 'Unknown')
                citation = doc.metadata.get('citation', '')
                formatted.append(
                    f"[Source {i}] {doc.page_content}\n"
                    f"Citation: {citation if citation else source}\n"
                )
            return "\n\n".join(formatted)
        
        self.rag_chain = (
            {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
            | self.prompt
            | self.llm
            | StrOutputParser()
        )
        
        self.callback = get_callback()
    
    def retrieve(
        self,
        query: str,
        filter_type: Optional[str] = None
    ) -> List[Document]:
        """
        Retrieve relevant documents from vector store.
        
        Args:
            query: Search query
            filter_type: Optional filter by document type (crop, fertilizer, weather, market)
            
        Returns:
            List of relevant documents
        """
        filter_metadata = {"type": filter_type} if filter_type else None
        
        docs = self.vector_store.similarity_search(
            query,
            k=self.top_k_results,
            filter_metadata=filter_metadata
        )
        
        # Log retrieval
        self.callback.log_retrieval(
            self.agent_id,
            query,
            [{"content": d.page_content[:200], "metadata": d.metadata} for d in docs],
            len(docs)
        )
        
        return docs
    
    def query_with_sources(self, query: str) -> Dict[str, Any]:
        """
        Query with RAG and return answer with source citations.
        
        Args:
            query: User question
            
        Returns:
            Dictionary with answer and source documents
        """
        operation_id = f"{self.agent_id}_{id(query)}"
        self.callback.agent_start(self.agent_id, query)
        
        try:
            # Retrieve documents
            docs = self.retrieve(query)
            
            # Generate answer
            answer = self.rag_chain.invoke(query)
            
            # Extract sources
            sources = []
            for doc in docs:
                sources.append({
                    "content": doc.page_content[:300],
                    "metadata": doc.metadata,
                    "citation": doc.metadata.get("citation", "")
                })
            
            response = {
                "agent_id": self.agent_id,
                "answer": answer,
                "sources": sources,
                "num_sources": len(sources)
            }
            
            self.callback.agent_end(self.agent_id, response, operation_id)
            
            return response
        
        except Exception as e:
            self.callback.log_error(self.agent_id, e, {"query": query})
            raise
    
    def execute(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute RAG agent (compatible with other agents' interface).
        
        Args:
            user_input: User query
            context: Optional context with filter hints
            
        Returns:
            Response dictionary
        """
        filter_type = None
        if context and "domain" in context:
            filter_type = context["domain"]
        
        # Query with RAG
        result = self.query_with_sources(user_input)
        
        return {
            "agent_id": self.agent_id,
            "output": result["answer"],
            "sources": result["sources"],
            "metadata": {
                "framework": "langchain",
                "num_sources": result["num_sources"]
            }
        }


def create_rag_agent() -> RAGRetrievalAgent:
    """Factory function to create RAG Agent"""
    return RAGRetrievalAgent()

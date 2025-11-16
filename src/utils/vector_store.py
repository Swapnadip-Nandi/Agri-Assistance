"""
Vector store management using Chroma and sentence-transformers.
Handles document embedding, storage, and similarity search for RAG.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional

from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings


class VectorStoreManager:
    """
    Manages vector database for agricultural knowledge base.
    Uses sentence-transformers for embeddings and Chroma for storage.
    """
    
    def __init__(
        self,
        persist_dir: str = "./data/chroma_db",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        collection_name: str = "agri_knowledge"
    ):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize or load vector store
        self.vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_dir)
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            length_function=len
        )
    
    def load_json_data(self, json_file_path: str) -> List[Document]:
        """
        Load and process JSON data into LangChain Documents.
        
        Args:
            json_file_path: Path to JSON file
            
        Returns:
            List of Document objects
        """
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        documents = []
        
        # Handle different JSON structures
        if 'crops' in data:
            for crop in data['crops']:
                doc_text = self._format_crop_doc(crop)
                documents.append(Document(
                    page_content=doc_text,
                    metadata={
                        "source": json_file_path,
                        "type": "crop",
                        "crop_id": crop['id'],
                        "crop_name": crop['name'],
                        "citation": crop.get('citation_url', '')
                    }
                ))
        
        elif 'fertilizers' in data:
            for fertilizer in data['fertilizers']:
                doc_text = self._format_fertilizer_doc(fertilizer)
                documents.append(Document(
                    page_content=doc_text,
                    metadata={
                        "source": json_file_path,
                        "type": "fertilizer",
                        "fertilizer_id": fertilizer['id'],
                        "fertilizer_name": fertilizer['name'],
                        "citation": fertilizer.get('citation_url', '')
                    }
                ))
        
        elif 'weather_patterns' in data:
            for pattern in data['weather_patterns']:
                doc_text = self._format_weather_doc(pattern)
                documents.append(Document(
                    page_content=doc_text,
                    metadata={
                        "source": json_file_path,
                        "type": "weather",
                        "weather_id": pattern['id'],
                        "season": pattern['season'],
                        "citation": pattern.get('citation_url', '')
                    }
                ))
        
        elif 'market_data' in data:
            for market in data['market_data']:
                doc_text = self._format_market_doc(market)
                documents.append(Document(
                    page_content=doc_text,
                    metadata={
                        "source": json_file_path,
                        "type": "market",
                        "market_id": market['id'],
                        "crop_name": market['crop'],
                        "citation": market.get('citation_url', '')
                    }
                ))
        
        return documents
    
    def _format_crop_doc(self, crop: Dict[str, Any]) -> str:
        """Format crop data into searchable text"""
        return f"""
Crop: {crop['name']} ({crop.get('hindi_name', '')})
Soil Requirements: pH {crop['soil_requirements']['ph_range']}, Type: {crop['soil_requirements']['type']}
Climate: Temperature {crop['climate_requirements']['temperature_celsius']}°C, Rainfall {crop['climate_requirements']['rainfall_mm_annual']}mm
Season: {crop['season']}
Growing Period: {crop['growing_period_days']} days
Water Requirement: {crop['water_requirement']}
Suitable Regions: {', '.join(crop['suitable_regions'])}
Recommended Fertilizer: NPK {crop['recommended_fertilizer']['npk_ratio']}
Source: {crop['source']}
"""
    
    def _format_fertilizer_doc(self, fertilizer: Dict[str, Any]) -> str:
        """Format fertilizer data into searchable text"""
        comp = fertilizer.get('composition', {})
        return f"""
Fertilizer: {fertilizer['name']} ({fertilizer.get('hindi_name', '')})
Type: {fertilizer['type']}
Composition: N:{comp.get('nitrogen_percent', 0)}% P:{comp.get('phosphorus_percent', 0)}% K:{comp.get('potassium_percent', 0)}%
Suitable for: {', '.join(fertilizer.get('suitable_for_crops', []))}
Application Rate: {fertilizer.get('application_rate_kg_per_hectare', [])} kg/hectare
Application Method: {fertilizer.get('application_method', '')}
Timing: {', '.join(fertilizer.get('timing', []))}
Precautions: {'; '.join(fertilizer.get('precautions', []))}
Source: {fertilizer.get('source', '')}
"""
    
    def _format_weather_doc(self, weather: Dict[str, Any]) -> str:
        """Format weather data into searchable text"""
        return f"""
Season: {weather['season']}
Months: {', '.join(weather['months'])}
Rainfall: {weather['characteristics']['rainfall_mm']}mm
Temperature: {weather['characteristics']['temperature_celsius']}°C
Humidity: {weather['characteristics']['humidity_percent']}%
Suitable Crops: {', '.join(weather['suitable_crops'])}
Activities: {'; '.join(weather['agricultural_activities'])}
Precautions: {'; '.join(weather['precautions'])}
Source: {weather['source']}
"""
    
    def _format_market_doc(self, market: Dict[str, Any]) -> str:
        """Format market data into searchable text"""
        regions_text = []
        for region in market['regions']:
            regions_text.append(
                f"{region['state']} ({region['mandi']}): ₹{region['modal_price_per_quintal']}/quintal"
            )
        
        return f"""
Crop: {market['crop']} ({market.get('hindi_name', '')})
Market Prices: {'; '.join(regions_text)}
MSP 2024: ₹{market['msp_2024']['price_per_quintal']}/quintal ({market['msp_2024']['variety']})
Price Trend: {market['price_trend']}
Demand: {market['demand']}
Source: {market['source']}
"""
    
    def index_knowledge_base(self, knowledge_base_dir: str) -> int:
        """
        Index all JSON files in knowledge base directory.
        
        Args:
            knowledge_base_dir: Path to directory containing JSON files
            
        Returns:
            Total number of documents indexed
        """
        kb_path = Path(knowledge_base_dir)
        all_documents = []
        
        for json_file in kb_path.glob("*.json"):
            docs = self.load_json_data(str(json_file))
            all_documents.extend(docs)
        
        if all_documents:
            # Split documents if needed
            split_docs = self.text_splitter.split_documents(all_documents)
            
            # Add to vector store
            self.vector_store.add_documents(split_docs)
            
            return len(split_docs)
        
        return 0
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Perform similarity search on vector store.
        
        Args:
            query: Search query
            k: Number of results to return
            filter_metadata: Optional metadata filters (e.g., {"type": "crop"})
            
        Returns:
            List of relevant documents
        """
        return self.vector_store.similarity_search(
            query,
            k=k,
            filter=filter_metadata
        )
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5
    ) -> List[tuple[Document, float]]:
        """
        Perform similarity search with relevance scores.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of (document, score) tuples
        """
        return self.vector_store.similarity_search_with_score(query, k=k)


# Global vector store instance
_global_vector_store: Optional[VectorStoreManager] = None


def get_vector_store() -> VectorStoreManager:
    """Get or create global vector store instance"""
    global _global_vector_store
    if _global_vector_store is None:
        _global_vector_store = VectorStoreManager()
    return _global_vector_store


def initialize_vector_store(knowledge_base_dir: str = "./src/data/knowledge_base") -> int:
    """Initialize and index vector store with knowledge base"""
    vector_store = get_vector_store()
    return vector_store.index_knowledge_base(knowledge_base_dir)

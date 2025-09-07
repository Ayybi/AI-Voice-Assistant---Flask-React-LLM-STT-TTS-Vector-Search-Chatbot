"""
Vector Database Service - Swappable vector DB providers (ChromaDB, FAISS)
"""
import os
import json
import numpy as np
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple

class BaseVectorDBService(ABC):
    """Abstract base class for vector database services"""
    
    @abstractmethod
    def add_documents(self, texts: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None) -> List[str]:
        """Add documents to the vector database"""
        pass
    
    @abstractmethod
    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents"""
        pass
    
    @abstractmethod
    def delete_collection(self, collection_name: str) -> bool:
        """Delete a collection"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available"""
        pass

class ChromaDBService(BaseVectorDBService):
    """ChromaDB vector database service"""
    
    def __init__(self, persist_directory: str = "./data/chromadb"):
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self._load_client()
    
    def _load_client(self):
        """Load the ChromaDB client"""
        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=self.persist_directory)
            # Create or get default collection
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )
        except ImportError:
            print("ChromaDB not installed. Install with: pip install chromadb")
        except Exception as e:
            print(f"Error loading ChromaDB: {e}")
    
    def add_documents(self, texts: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None) -> List[str]:
        """Add documents to ChromaDB"""
        if not self.collection:
            return []
        
        try:
            # Generate IDs
            ids = [f"doc_{i}" for i in range(len(texts))]
            
            # Prepare metadatas
            if metadatas is None:
                metadatas = [{"text": text} for text in texts]
            
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            return ids
        except Exception as e:
            print(f"Error adding documents to ChromaDB: {e}")
            return []
    
    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents in ChromaDB"""
        if not self.collection:
            return []
        
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=k
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    distance = results['distances'][0][i] if results['distances'] else 0.0
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    formatted_results.append((doc, distance, metadata))
            
            return formatted_results
        except Exception as e:
            print(f"Error searching ChromaDB: {e}")
            return []
    
    def delete_collection(self, collection_name: str) -> bool:
        """Delete a collection in ChromaDB"""
        if not self.client:
            return False
        
        try:
            self.client.delete_collection(collection_name)
            return True
        except Exception as e:
            print(f"Error deleting collection: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if ChromaDB is available"""
        return self.collection is not None

class FAISSService(BaseVectorDBService):
    """FAISS vector database service"""
    
    def __init__(self, index_path: str = "./data/faiss"):
        self.index_path = index_path
        self.index = None
        self.documents = []
        self.metadatas = []
        self._load_index()
    
    def _load_index(self):
        """Load or create FAISS index"""
        try:
            import faiss
            import pickle
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
            
            # Try to load existing index
            if os.path.exists(f"{self.index_path}.index"):
                self.index = faiss.read_index(f"{self.index_path}.index")
                with open(f"{self.index_path}.docs", 'rb') as f:
                    self.documents = pickle.load(f)
                with open(f"{self.index_path}.meta", 'rb') as f:
                    self.metadatas = pickle.load(f)
            else:
                # Create new index (will be initialized when first document is added)
                self.index = None
                self.documents = []
                self.metadatas = []
        except ImportError:
            print("FAISS not installed. Install with: pip install faiss-cpu")
        except Exception as e:
            print(f"Error loading FAISS index: {e}")
    
    def _save_index(self):
        """Save FAISS index to disk"""
        if not self.index:
            return
        
        try:
            import pickle
            faiss.write_index(self.index, f"{self.index_path}.index")
            with open(f"{self.index_path}.docs", 'wb') as f:
                pickle.dump(self.documents, f)
            with open(f"{self.index_path}.meta", 'wb') as f:
                pickle.dump(self.metadatas, f)
        except Exception as e:
            print(f"Error saving FAISS index: {e}")
    
    def add_documents(self, texts: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None) -> List[str]:
        """Add documents to FAISS"""
        try:
            import faiss
            import numpy as np
            
            embeddings_array = np.array(embeddings, dtype=np.float32)
            
            if self.index is None:
                # Create new index
                dimension = embeddings_array.shape[1]
                self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
            
            # Add to index
            self.index.add(embeddings_array)
            
            # Store documents and metadatas
            self.documents.extend(texts)
            if metadatas is None:
                metadatas = [{"text": text} for text in texts]
            self.metadatas.extend(metadatas)
            
            # Save index
            self._save_index()
            
            # Generate IDs
            start_id = len(self.documents) - len(texts)
            return [f"doc_{i}" for i in range(start_id, len(self.documents))]
        except Exception as e:
            print(f"Error adding documents to FAISS: {e}")
            return []
    
    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents in FAISS"""
        if not self.index:
            return []
        
        try:
            import numpy as np
            
            query_array = np.array([query_embedding], dtype=np.float32)
            scores, indices = self.index.search(query_array, k)
            
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.documents):
                    results.append((self.documents[idx], float(score), self.metadatas[idx]))
            
            return results
        except Exception as e:
            print(f"Error searching FAISS: {e}")
            return []
    
    def delete_collection(self, collection_name: str) -> bool:
        """Delete collection (reset FAISS index)"""
        try:
            if os.path.exists(f"{self.index_path}.index"):
                os.remove(f"{self.index_path}.index")
            if os.path.exists(f"{self.index_path}.docs"):
                os.remove(f"{self.index_path}.docs")
            if os.path.exists(f"{self.index_path}.meta"):
                os.remove(f"{self.index_path}.meta")
            
            self.index = None
            self.documents = []
            self.metadatas = []
            return True
        except Exception as e:
            print(f"Error deleting collection: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if FAISS is available"""
        return True  # FAISS is always available if installed

class MockVectorDBService(BaseVectorDBService):
    """Mock vector database service for development/testing"""
    
    def __init__(self):
        self.documents = []
        self.embeddings = []
        self.metadatas = []
    
    def add_documents(self, texts: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None) -> List[str]:
        """Add documents to mock database"""
        self.documents.extend(texts)
        self.embeddings.extend(embeddings)
        if metadatas is None:
            metadatas = [{"text": text} for text in texts]
        self.metadatas.extend(metadatas)
        
        # Generate IDs
        start_id = len(self.documents) - len(texts)
        return [f"doc_{i}" for i in range(start_id, len(self.documents))]
    
    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents in mock database"""
        if not self.documents:
            return []
        
        # Simple mock search - return first k documents with random scores
        import random
        results = []
        for i in range(min(k, len(self.documents))):
            score = random.random()
            results.append((self.documents[i], score, self.metadatas[i]))
        
        return results
    
    def delete_collection(self, collection_name: str) -> bool:
        """Delete collection (reset mock database)"""
        self.documents = []
        self.embeddings = []
        self.metadatas = []
        return True
    
    def is_available(self) -> bool:
        """Mock service is always available"""
        return True

class VectorDBService:
    """Main vector database service with provider switching"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the vector DB provider based on configuration"""
        vector_db_type = self.config.get('VECTOR_DB_TYPE', 'chromadb')
        
        if vector_db_type == 'chromadb':
            persist_dir = self.config.get('CHROMADB_PATH', './data/chromadb')
            self.current_provider = ChromaDBService(persist_dir)
        elif vector_db_type == 'faiss':
            index_path = self.config.get('FAISS_INDEX_PATH', './data/faiss')
            self.current_provider = FAISSService(index_path)
        else:
            self.current_provider = MockVectorDBService()
        
        if not self.current_provider.is_available():
            self.current_provider = MockVectorDBService()
    
    def add_documents(self, texts: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None) -> List[str]:
        """Add documents to the vector database"""
        return self.current_provider.add_documents(texts, embeddings, metadatas)
    
    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents"""
        return self.current_provider.search(query_embedding, k)
    
    def delete_collection(self, collection_name: str) -> bool:
        """Delete a collection"""
        return self.current_provider.delete_collection(collection_name)
    
    def switch_provider(self, provider_type: str, **kwargs):
        """Switch to a different vector DB provider"""
        if provider_type == "chromadb":
            self.current_provider = ChromaDBService(kwargs.get('persist_directory', './data/chromadb'))
        elif provider_type == "faiss":
            self.current_provider = FAISSService(kwargs.get('index_path', './data/faiss'))
        else:
            self.current_provider = MockVectorDBService()
    
    def get_current_provider(self) -> str:
        """Get the name of the current provider"""
        return type(self.current_provider).__name__

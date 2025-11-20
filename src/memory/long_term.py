"""Long-term memory using vector database for persistence."""

from typing import Any, Dict, List, Optional
from datetime import datetime

from pydantic import BaseModel


class Document(BaseModel):
    """A document to be stored in long-term memory."""

    id: str
    content: str
    metadata: Dict[str, Any] = {}
    embedding: Optional[List[float]] = None
    created_at: datetime = datetime.now()


class SearchResult(BaseModel):
    """Result from a similarity search."""

    document: Document
    score: float  # Similarity score


class LongTermMemory:
    """Long-term memory using vector database for semantic search.

    This provides persistent storage and semantic search over documents,
    knowledge base articles, past conversations, and other information.
    """

    def __init__(
        self,
        collection_name: str = "xantuus_memory",
        embedding_model: str = "all-MiniLM-L6-v2",
    ) -> None:
        """Initialize long-term memory.

        Args:
            collection_name: Name of the vector database collection
            embedding_model: Model to use for embeddings
        """
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self._client: Optional[Any] = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the vector database client."""
        try:
            import chromadb
            self._client = chromadb.Client()
            # TODO: For production, use persistent client
            # self._client = chromadb.PersistentClient(path="./chroma_data")
        except ImportError:
            print("Warning: chromadb not installed, long-term memory disabled")
            self._client = None

    async def add(
        self,
        content: str,
        doc_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Add a document to long-term memory.

        Args:
            content: Document content
            doc_id: Optional document ID (generated if not provided)
            metadata: Optional metadata

        Returns:
            Document ID
        """
        if self._client is None:
            return ""

        doc_id = doc_id or f"doc_{datetime.now().timestamp()}"

        try:
            collection = self._client.get_or_create_collection(
                name=self.collection_name
            )

            collection.add(
                documents=[content],
                ids=[doc_id],
                metadatas=[metadata or {}],
            )

            return doc_id

        except Exception as e:
            print(f"Error adding document: {e}")
            return ""

    async def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """Search for similar documents.

        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            List of search results
        """
        if self._client is None:
            return []

        try:
            collection = self._client.get_or_create_collection(
                name=self.collection_name
            )

            results = collection.query(
                query_texts=[query],
                n_results=top_k,
                where=filter_metadata,
            )

            search_results = []
            if results["documents"] and results["documents"][0]:
                for i, doc_content in enumerate(results["documents"][0]):
                    doc_id = results["ids"][0][i]
                    metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                    distance = results["distances"][0][i] if results["distances"] else 0.0

                    # Convert distance to similarity score (lower distance = higher similarity)
                    score = 1.0 / (1.0 + distance)

                    doc = Document(
                        id=doc_id,
                        content=doc_content,
                        metadata=metadata,
                    )

                    search_results.append(SearchResult(document=doc, score=score))

            return search_results

        except Exception as e:
            print(f"Error searching documents: {e}")
            return []

    async def delete(self, doc_id: str) -> bool:
        """Delete a document from memory.

        Args:
            doc_id: Document ID to delete

        Returns:
            True if successful
        """
        if self._client is None:
            return False

        try:
            collection = self._client.get_or_create_collection(
                name=self.collection_name
            )
            collection.delete(ids=[doc_id])
            return True

        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

    async def clear(self) -> bool:
        """Clear all documents from memory.

        Returns:
            True if successful
        """
        if self._client is None:
            return False

        try:
            self._client.delete_collection(name=self.collection_name)
            return True

        except Exception as e:
            print(f"Error clearing memory: {e}")
            return False

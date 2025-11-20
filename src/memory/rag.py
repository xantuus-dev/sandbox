"""Retrieval-Augmented Generation (RAG) system for knowledge grounding."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from src.memory.long_term import LongTermMemory, SearchResult


class RAGContext(BaseModel):
    """Context retrieved for RAG."""

    query: str
    retrieved_documents: List[SearchResult]
    context_text: str
    sources: List[str] = []


class RAGSystem:
    """Retrieval-Augmented Generation system.

    This system grounds agent responses in enterprise knowledge by retrieving
    relevant information from the knowledge base before generating responses.
    """

    def __init__(
        self,
        memory: LongTermMemory,
        top_k: int = 5,
        min_score: float = 0.7,
    ) -> None:
        """Initialize RAG system.

        Args:
            memory: Long-term memory instance for retrieval
            top_k: Number of documents to retrieve
            min_score: Minimum similarity score to include
        """
        self.memory = memory
        self.top_k = top_k
        self.min_score = min_score

    async def retrieve_context(
        self,
        query: str,
        filter_metadata: Optional[Dict[str, Any]] = None,
    ) -> RAGContext:
        """Retrieve relevant context for a query.

        Args:
            query: The query to retrieve context for
            filter_metadata: Optional metadata filters

        Returns:
            RAG context with retrieved documents
        """
        # Search for relevant documents
        results = await self.memory.search(
            query=query,
            top_k=self.top_k,
            filter_metadata=filter_metadata,
        )

        # Filter by minimum score
        filtered_results = [r for r in results if r.score >= self.min_score]

        # Format context text
        context_parts = []
        sources = []

        for i, result in enumerate(filtered_results, 1):
            context_parts.append(
                f"[Document {i}] (Score: {result.score:.2f})\n{result.document.content}\n"
            )
            sources.append(result.document.id)

        context_text = "\n".join(context_parts) if context_parts else "No relevant context found."

        return RAGContext(
            query=query,
            retrieved_documents=filtered_results,
            context_text=context_text,
            sources=sources,
        )

    async def augment_prompt(
        self,
        query: str,
        base_prompt: str,
        filter_metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Augment a prompt with retrieved context.

        Args:
            query: The query to retrieve context for
            base_prompt: The base prompt to augment
            filter_metadata: Optional metadata filters

        Returns:
            Augmented prompt with context
        """
        context = await self.retrieve_context(query, filter_metadata)

        augmented = f"""You are answering based on the following retrieved context:

{context.context_text}

Now, respond to this request:
{base_prompt}

Make sure to ground your response in the provided context. If the context doesn't contain relevant information, acknowledge that."""

        return augmented

    async def ingest_knowledge(
        self,
        documents: List[Dict[str, Any]],
    ) -> int:
        """Ingest multiple knowledge documents into the system.

        Args:
            documents: List of documents with 'content' and optional 'metadata'

        Returns:
            Number of documents successfully ingested
        """
        success_count = 0

        for doc in documents:
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})

            if content:
                doc_id = await self.memory.add(
                    content=content,
                    metadata=metadata,
                )
                if doc_id:
                    success_count += 1

        return success_count

    async def ingest_from_file(
        self,
        file_path: str,
        chunk_size: int = 1000,
        overlap: int = 200,
    ) -> int:
        """Ingest knowledge from a file.

        Args:
            file_path: Path to the file to ingest
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks

        Returns:
            Number of chunks successfully ingested
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Split into overlapping chunks
            chunks = []
            start = 0
            while start < len(content):
                end = start + chunk_size
                chunk = content[start:end]
                chunks.append({
                    "content": chunk,
                    "metadata": {
                        "source": file_path,
                        "chunk_index": len(chunks),
                    },
                })
                start += chunk_size - overlap

            return await self.ingest_knowledge(chunks)

        except Exception as e:
            print(f"Error ingesting file: {e}")
            return 0

from rank_bm25 import BM25Okapi

from app.rag.vector_store import collection, generate_embedding


class HybridSearch:

    def __init__(self):
        self.bm25 = None
        self.documents = []
        self.metadatas = []
        self.document_ids = []

        self.build_bm25_index()

    def build_bm25_index(self):

        data = collection.get(
            include=["documents", "metadatas"]
        )

        self.documents = data.get("documents") or []
        self.metadatas = data.get("metadatas") or []
        self.document_ids = data.get("ids") or []

        if not self.documents:
            print("No documents available for BM25 indexing.")
            return

        tokenized_documents = [
            document.lower().split()
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(tokenized_documents)

        print(
            f"BM25 index ready: {len(self.documents)} chunks"
        )

    def search(self, query: str, top_k: int = 5):

        if not self.documents:
            return []

        # 1. Vector search
        query_embedding = generate_embedding(query)

        vector_results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        # 2. BM25 search
        tokenized_query = query.lower().split()

        bm25_scores = self.bm25.get_scores(tokenized_query)

        bm25_indices = sorted(
            range(len(bm25_scores)),
            key=lambda i: bm25_scores[i],
            reverse=True
        )[:top_k]

        # 3. Reciprocal Rank Fusion
        fused_scores = {}
        result_map = {}

        def add_result(doc_id, document, metadata, rank):

            fused_scores[doc_id] = (
                fused_scores.get(doc_id, 0)
                + 1 / (60 + rank)
            )

            result_map[doc_id] = {
                "id": doc_id,
                "text": document,
                "metadata": metadata
            }

        # Add vector results
        vector_documents = vector_results.get("documents", [[]])[0]
        vector_metadatas = vector_results.get("metadatas", [[]])[0]
        vector_ids = vector_results.get("ids", [[]])[0]

        for rank, (doc_id, document, metadata) in enumerate(
            zip(vector_ids, vector_documents, vector_metadatas),
            start=1
        ):
            add_result(doc_id, document, metadata, rank)

        # Add BM25 results
        for rank, index in enumerate(bm25_indices, start=1):

            add_result(
                self.document_ids[index],
                self.documents[index],
                self.metadatas[index],
                rank
            )

        # 4. Return fused results
        ranked_results = sorted(
            fused_scores,
            key=fused_scores.get,
            reverse=True
        )[:top_k]

        return [
            {
                **result_map[doc_id],
                "score": fused_scores[doc_id]
            }
            for doc_id in ranked_results
        ]


hybrid_search = HybridSearch()
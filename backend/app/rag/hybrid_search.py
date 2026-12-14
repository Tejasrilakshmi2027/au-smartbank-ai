
import re

from rank_bm25 import BM25Okapi
from app.rag.query_translation import translate_query_for_retrieval
from app.rag.vector_store import collection, generate_embedding


# Product-specific document hints.
# These hints affect ranking only, not answer content.
PRODUCT_PROFILES = [
    {
        "triggers": ["au value", "value savings account"],
        "preferred": ["resident-savings-accounts"],
        "excluded": ["nri", "au-lite"],
    },
    {
        "triggers": [
            "resident savings account",
            "resident savings accounts",
            "savings account charges",
            "charges for a savings account",
            "savings account fees",
            "resident savings"
        ],
        "preferred": [
            "resident-savings-accounts"
        ],
        "excluded": [
            "nri",
            "au-lite"
        ],
    },
    {
        "triggers": ["education loan"],
        "preferred": ["education-loan"],
        "excluded": [],
    },
    {
        "triggers": ["debit card"],
        "preferred": ["debit-card"],
        "excluded": [],
    },
    {
        "triggers": ["gold loan"],
        "preferred": ["gold-loan"],
        "excluded": [],
    },
    {
        "triggers": ["personal loan"],
        "preferred": ["personal-loan"],
        "excluded": [],
    },
    {
        "triggers": ["home loan"],
        "preferred": ["home-loan", "homeloan"],
        "excluded": [],
    },
]


def tokenize(text: str) -> list[str]:
    """Normalize text and preserve numbers and Unicode words."""
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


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
            self.bm25 = None
            print("No documents available for BM25 indexing.")
            return

        tokenized_documents = [
            tokenize(document)
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(tokenized_documents)

        print(
            f"BM25 index ready: {len(self.documents)} chunks"
        )

    def get_product_profile(self, query: str):
        normalized_query = query.lower()

        for profile in PRODUCT_PROFILES:
            if any(
                trigger in normalized_query
                for trigger in profile["triggers"]
            ):
                return profile

        return None

    def apply_product_ranking(self, results, query):

        profile = self.get_product_profile(query)

        if not profile:
            return results

        for result in results:
            source = result["metadata"].get("source", "").lower()

            preferred_match = any(
                hint in source
                for hint in profile["preferred"]
            )

            excluded_match = any(
                hint in source
                for hint in profile["excluded"]
            )

            if preferred_match:
                result["score"] += 0.02

            elif excluded_match:
                result["score"] = max(
                    0,
                    result["score"] - 0.015
                )

        return sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )

    
    def search(self, query: str, top_k: int = 5):

        if not self.documents or self.bm25 is None:
            return []

        # Translate Telugu/Hindi into English for retrieval.
        try:
            retrieval_query = translate_query_for_retrieval(query)
        except Exception as error:
            print("Multilingual retrieval translation failed:", error)
            return []

        total_documents = collection.count()

        if total_documents == 0:
            return []

        candidate_pool = min(
            max(top_k * 4, 20),
            total_documents
        )

        # 1. Vector retrieval using translated query.
        query_embedding = generate_embedding(retrieval_query)

        vector_results = collection.query(
            query_embeddings=[query_embedding],
            n_results=candidate_pool,
            include=["documents", "metadatas", "distances"]
        )

        # 2. BM25 retrieval using translated query.
        tokenized_query = tokenize(retrieval_query)

        bm25_scores = self.bm25.get_scores(tokenized_query)

        bm25_indices = sorted(
            range(len(bm25_scores)),
            key=lambda index: bm25_scores[index],
            reverse=True
        )[:candidate_pool]

        # 3. Reciprocal Rank Fusion.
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

        vector_documents = vector_results.get(
            "documents", [[]]
        )[0]

        vector_metadatas = vector_results.get(
            "metadatas", [[]]
        )[0]

        vector_ids = vector_results.get(
            "ids", [[]]
        )[0]

        for rank, (doc_id, document, metadata) in enumerate(
            zip(vector_ids, vector_documents, vector_metadatas),
            start=1
        ):
            add_result(doc_id, document, metadata, rank)

        for rank, index in enumerate(bm25_indices, start=1):

            add_result(
                self.document_ids[index],
                self.documents[index],
                self.metadatas[index],
                rank
            )

        ranked_results = sorted(
            fused_scores,
            key=fused_scores.get,
            reverse=True
        )

        results = [
            {
                **result_map[doc_id],
                "score": fused_scores[doc_id]
            }
            for doc_id in ranked_results
        ]

        # 4. Product-specific ranking uses translated English query.
        results = self.apply_product_ranking(
            results,
            retrieval_query
        )

        return results[:top_k]


        # def add_result(doc_id, document, metadata, rank):

        #     fused_scores[doc_id] = (
        #         fused_scores.get(doc_id, 0)
        #         + 1 / (60 + rank)
        #     )

        #     result_map[doc_id] = {
        #         "id": doc_id,
        #         "text": document,
        #         "metadata": metadata
        #     }

        # vector_documents = vector_results.get(
        #     "documents", [[]]
        # )[0]

        # vector_metadatas = vector_results.get(
        #     "metadatas", [[]]
        # )[0]

        # vector_ids = vector_results.get(
        #     "ids", [[]]
        # )[0]

        # for rank, (doc_id, document, metadata) in enumerate(
        #     zip(
        #         vector_ids,
        #         vector_documents,
        #         vector_metadatas
        #     ),
        #     start=1
        # ):
        #     add_result(
        #         doc_id,
        #         document,
        #         metadata,
        #         rank
        #     )

        # for rank, index in enumerate(
        #     bm25_indices,
        #     start=1
        # ):
        #     add_result(
        #         self.document_ids[index],
        #         self.documents[index],
        #         self.metadatas[index],
        #         rank
        #     )

        # # 4. Build fused result list
        # ranked_results = sorted(
        #     fused_scores,
        #     key=fused_scores.get,
        #     reverse=True
        # )

        # results = [
        #     {
        #         **result_map[doc_id],
        #         "score": fused_scores[doc_id]
        #     }
        #     for doc_id in ranked_results
        # ]

        # # 5. Apply explicit product-specific ranking hints
        # results = self.apply_product_ranking(
        #     results,
        #     query
        # )

        # return results[:top_k]


hybrid_search = HybridSearch()

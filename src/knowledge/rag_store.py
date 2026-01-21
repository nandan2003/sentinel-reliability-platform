import chromadb
from chromadb.utils import embedding_functions
from config import Config

class RAGStore:

    # TODO: Switch to PGVector for production. Chroma is fine for local dev
    # but doesn't scale to multi-tenant workloads.

    def __init__(self):
        self.client = chromadb.PersistentClient(path=Config.RAG_PATH)
        self.emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection(name="sre_docs", embedding_function=self.emb_fn)
        self._seed_knowledge()

    def _seed_knowledge(self):
        if self.collection.count() == 0:
            docs = [
                "Flask KeyError: Use request.json.get('key') to avoid crashes if key is missing.",
                "TypeError in Math: Ensure variables are cast to int/float before arithmetic.",
                "ZeroDivisionError: Wrap division operations in try/except blocks."
            ]
            self.collection.add(documents=docs, ids=["key_err", "type_err", "div_err"])

    def query(self, text: str) -> str:
        results = self.collection.query(query_texts=[text], n_results=1)
        if results['documents']:
            return results['documents'][0][0]
        return "General Advice: Use defensive coding (try/except)."

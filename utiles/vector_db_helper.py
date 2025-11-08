from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

def create_vector_index(text_list, model_name='all-MiniLM-L6-v2'):
    """
    Creates a FAISS vector index for a list of texts.
    Returns (index, embedder, embeddings)
    """
    try:
        embedder = SentenceTransformer(model_name)
        embeddings = embedder.encode(text_list, convert_to_numpy=True)
        index = faiss.IndexFlatL2(embeddings.shape[1])
        index.add(embeddings)
        return index, embedder, embeddings
    except Exception as e:
        print(f"❌ Error creating vector index: {e}")
        return None, None, None

def get_top_k(text_query, embedder, index, text_list, k=2):
    """
    Retrieves top k most relevant texts for a given query.
    """
    try:
        query_vec = embedder.encode([text_query], convert_to_numpy=True)
        _, indices = index.search(query_vec, k)
        return [text_list[i] for i in indices[0]]
    except Exception as e:
        print(f"❌ Error retrieving vectors: {e}")
        return []

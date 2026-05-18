from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Tuple

def get_similar_posts(target_content: str, corpus: List[Tuple[str, str]], top_k: int = 3) -> List[Tuple[str, float]]:
    """
    Find similar posts using TF-IDF and Cosine Similarity.
    corpus: List of tuples (post_id, content)
    Returns: List of tuples (post_id, similarity_score)
    """
    if not corpus:
        return []
        
    # As per tip: use char_wb analyzer with ngram_range (2, 4)
    vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4))
    
    corpus_ids = [post_id for post_id, _ in corpus]
    corpus_contents = [content for _, content in corpus]
    
    all_texts = [target_content] + corpus_contents
    
    try:
        tfidf_matrix = vectorizer.fit_transform(all_texts)
    except ValueError:
        return []
        
    target_vector = tfidf_matrix[0:1]
    corpus_vectors = tfidf_matrix[1:]
    
    similarities = cosine_similarity(target_vector, corpus_vectors).flatten()
    
    num_results = min(top_k, len(similarities))
    top_indices = similarities.argsort()[::-1][:num_results]
    
    results = []
    for idx in top_indices:
        post_id = corpus_ids[idx]
        score = float(similarities[idx])
        results.append((post_id, score))
        
    return results

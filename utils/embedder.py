from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Initialize the model once
_model = SentenceTransformer("all-MiniLM-L6-v2")

def calculate_skills_similarity(jd_skills: list, candidate_skills: list) -> float:
    """Returns cosine similarity between skill sets (0.0 to 1.0)."""
    if not jd_skills or not candidate_skills:
        return 0.0
        
    jd_text = " ".join(jd_skills)
    cand_text = " ".join(candidate_skills)
    
    jd_embedding = _model.encode([jd_text])
    cand_embedding = _model.encode([cand_text])
    
    similarity = cosine_similarity(jd_embedding, cand_embedding)[0][0]
    return float(similarity)

import json
import os
from langchain_core.prompts import PromptTemplate
from agents.jd_parser import get_llm

DIMENSION_WEIGHTS = {
    "skills_match": 0.30,
    "experience_relevance": 0.25,
    "education_certs": 0.15,
    "project_portfolio": 0.20,
    "communication_quality": 0.10
}

def score_candidate(jd_json: dict, candidate_json: dict, similarity_score: float) -> dict:
    """Scores a candidate across 5 dimensions using LLM."""
    llm = get_llm()
    
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "scoring_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as file:
        template_str = file.read()
        
    prompt = PromptTemplate(
        template=template_str, 
        input_variables=["jd_json", "candidate_json", "similarity"]
    )
    chain = prompt | llm
    
    scaled_similarity = round(similarity_score * 10, 2)
    
    response = chain.invoke({
        "jd_json": json.dumps(jd_json),
        "candidate_json": json.dumps(candidate_json),
        "similarity": scaled_similarity
    })
    
    try:
        content = response.content if hasattr(response, "content") else response
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].strip()
        scores = json.loads(content)
        
        # Calculate weighted total
        total_score = 0.0
        for dimension, weight in DIMENSION_WEIGHTS.items():
            if dimension in scores and "score" in scores[dimension]:
                # Ensure score is a number
                dim_score = float(scores[dimension]["score"])
                total_score += dim_score * weight
                
        scores["total_score"] = round(total_score, 2)
        
        if total_score >= 7.0:
            scores["recommendation"] = "SHORTLIST"
        elif total_score >= 5.0:
            scores["recommendation"] = "MAYBE"
        else:
            scores["recommendation"] = "REJECT"
            
        return scores
        
    except Exception as e:
        print(f"Error scoring candidate: {e}")
        return {
            "total_score": 0.0,
            "recommendation": "ERROR"
        }

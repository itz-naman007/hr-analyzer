import json
import spacy
import os
from agents.jd_parser import get_llm
from langchain_core.prompts import PromptTemplate

# Load spaCy NER model, fallback to empty if not found
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None

def extract_entities(text: str) -> dict:
    """Uses spaCy to extract basic entities (Name, Org) as fallback/helper."""
    entities = {"PERSON": [], "ORG": []}
    if not nlp:
        return entities
        
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ in entities:
            if ent.text not in entities[ent.label_]:
                entities[ent.label_].append(ent.text)
    return entities

def parse_resume(resume_text: str) -> dict:
    """Parses resume text into a structured JSON using LLM."""
    llm = get_llm()
    
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "resume_parse_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as file:
        template_str = file.read()
        
    prompt = PromptTemplate(template=template_str, input_variables=["resume_text"])
    chain = prompt | llm
    
    response = chain.invoke({"resume_text": resume_text})
    
    try:
        content = response.content if hasattr(response, "content") else response
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].strip()
        return json.loads(content)
    except Exception as e:
        print(f"Error parsing resume response: {e}")
        # Basic fallback structure
        return {
            "name": "Unknown",
            "email": "",
            "phone": "",
            "skills": [],
            "work_experience": [],
            "education": [],
            "certifications": [],
            "projects": []
        }

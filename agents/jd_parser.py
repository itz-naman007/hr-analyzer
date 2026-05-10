import json
import os
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_community.llms import Ollama
from dotenv import load_dotenv

load_dotenv()

def get_llm():
    """Returns the configured LLM based on environment variables."""
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key:
        return ChatGroq(model_name="llama-3.1-8b-instant", groq_api_key=groq_api_key, temperature=0)
    return Ollama(model="llama3", temperature=0)

def parse_jd(jd_text: str) -> dict:
    """Parses a Job Description text into structured JSON."""
    llm = get_llm()
    
    # Path relative to project root
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "jd_parse_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as file:
        template_str = file.read()
        
    prompt = PromptTemplate(template=template_str, input_variables=["jd_text"])
    chain = prompt | llm
    
    response = chain.invoke({"jd_text": jd_text})
    
    # Try parsing the string to dict
    try:
        content = response.content if hasattr(response, "content") else response
        # Extract json part if wrapped in markdown
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].strip()
        return json.loads(content)
    except Exception as e:
        print(f"Error parsing JD response: {e}")
        return {
            "title": "Unknown",
            "required_skills": [],
            "nice_to_have": [],
            "experience_years": 0,
            "education": "",
            "domain": ""
        }

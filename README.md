# HR Resume Shortlisting Agent

## Project Overview
This project is an automated HR shortlisting application that processes a provided Job Description (JD) and a set of candidate resumes (PDF or DOCX). It extracts structured data from both inputs, calculates how well each candidate matches the job requirements, and generates a ranked shortlist. The goal is to provide a consistent, structured, and explainable method for scoring candidates against specific criteria.

## How It Works
1. **Input Parsing**: The system takes a Job Description and converts the raw text into a structured JSON format (extracting title, skills, experience, etc.) using an LLM. 
2. **Resume Extraction**: It reads uploaded candidate resumes, uses Named Entity Recognition (NER) to pull out specific fields, and then structures the text into standard categories like work experience, education, and skills.
3. **Skill Matching**: The application takes the extracted skills from the JD and the candidate, converts them into mathematical vectors (embeddings), and calculates the cosine similarity to measure how closely the candidate's skills align with the requirements.
4. **Scoring**: Candidates are scored on a scale of 1 to 10 across five distinct dimensions (Skills Match, Experience Relevance, Education, Portfolio, and Communication). Each dimension is given a weighted percentage to calculate a final score out of 10.
5. **Reporting**: The final output is displayed in a user interface and can be exported as a styled HTML report. Human reviewers can manually override system-generated scores with documented reasons.

## Technology Stack
- **Python**: Core programming language.
- **Streamlit**: Web interface framework used for file uploads and displaying results.
- **LangChain**: Framework for managing prompts and interactions with the LLM.
- **Groq API / Ollama**: The Large Language Model provider used to parse unstructured text into structured JSON.
- **spaCy**: Natural Language Processing library used for Named Entity Recognition (NER) on resumes.
- **Sentence Transformers**: Used to generate embeddings from text (`all-MiniLM-L6-v2`) to compare skill similarities.
- **pdfplumber & python-docx**: Libraries for extracting raw text from PDF and Word documents.
- **Jinja2**: Templating engine for generating the final HTML reports.

## What Makes This a Professional Submission
- **Separation of Concerns**: The codebase is split into distinct directories: `agents/` for LLM logic, `utils/` for helper functions, `prompts/` for text templates, and `templates/` for HTML. This makes the project maintainable and easy to navigate.
- **No Hardcoded Paths**: File references use Python's `os.path` library to dynamically locate resources, ensuring the application runs without errors regardless of the directory it is executed from.
- **Secure Configuration**: API keys are not stored in the source code or UI. They are managed through a `.env` file, which is standard practice for security.
- **Custom UI Styling**: Instead of relying on Streamlit's default theme, the application injects custom CSS to use specific typography (Inter font), standard corporate color palettes (slate and blue), and clean spacing.
- **Error Handling & Fallbacks**: The code anticipates failures (e.g., if the LLM returns improperly formatted JSON or a file fails to read) and applies default fallback values so the application does not crash.
- **Human-in-the-loop Design**: The inclusion of an override feature acknowledges that automated systems are not perfect, providing a documented way for a human reviewer to adjust the final outcome.

## Setup Instructions
1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Download the required language model for spaCy:
   ```bash
   python -m spacy download en_core_web_sm
   ```
4. Create a `.env` file in the root directory and add your API key (if using Groq):
   ```
   GROQ_API_KEY=your_api_key_here
   ```
5. Run the application:
   ```bash
   streamlit run app.py
   ```

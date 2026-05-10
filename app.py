import streamlit as st
import json
import os
from agents.jd_parser import parse_jd
from agents.resume_parser import parse_resume
from agents.scoring_agent import score_candidate
from agents.ranker import rank_candidates
from utils.pdf_reader import extract_pdf_text
from utils.docx_reader import extract_docx_text
from utils.embedder import calculate_skills_similarity
from utils.report_generator import generate_html_report
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(page_title="HR Shortlisting Agent", layout="wide")
st.title("HR Resume Shortlisting Agent")

# Custom CSS for a premium look
st.markdown("""
<style>
    /* Main background and fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
    
    .stApp {
        background-color: #0B0F19;
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #F8FAFC !important;
        font-weight: 600 !important;
        letter-spacing: -0.025em;
    }
    
    /* Uploaders */
    [data-testid="stFileUploadDropzone"] {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        transition: all 0.2s ease;
    }
    
    [data-testid="stFileUploadDropzone"]:hover {
        border-color: #3B82F6;
        background: #1E293B;
    }
    
    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #0F172A !important;
        border-radius: 10px !important;
        border: 1px solid #1E293B !important;
        margin-bottom: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #2563EB;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 500;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
    }
    
    .stButton > button:hover {
        background-color: #1D4ED8;
        transform: translateY(-1px);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        color: white;
    }
    
    /* Progress Bar */
    .stProgress > div > div > div {
        background-color: #3B82F6;
    }
    
    /* Text Inputs and Number Inputs */
    .stTextInput input, .stNumberInput input {
        background-color: #1E293B;
        border: 1px solid #334155;
        color: #F8FAFC;
        border-radius: 6px;
    }
    
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #3B82F6;
        box-shadow: 0 0 0 1px #3B82F6;
    }
</style>
""", unsafe_allow_html=True)

# ── Upload Section ────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    jd_file = st.file_uploader("Upload Job Description (.txt / .pdf)", type=["txt", "pdf"])
with col2:
    resume_files = st.file_uploader("Upload Resumes", type=["pdf", "docx"], accept_multiple_files=True)

run_button = st.button("Run Shortlisting")

if run_button and jd_file and resume_files:
    # 1. Parse JD
    with st.spinner("Parsing JD..."):
        if jd_file.name.endswith(".pdf"):
            jd_text = extract_pdf_text(jd_file)
        else:
            jd_text = jd_file.read().decode("utf-8")
            
        jd_json = parse_jd(jd_text)
    
    st.success(f"JD Parsed: {jd_json.get('title', 'Role')}")
    with st.expander("View Extracted JD Details"):
        st.json(jd_json)

    # 2. Process Resumes
    results = []
    progress_bar = st.progress(0)
    
    for i, rf in enumerate(resume_files):
        with st.spinner(f"Processing {rf.name}..."):
            # Extract text
            if rf.name.endswith(".pdf"):
                text = extract_pdf_text(rf)
            else:
                text = extract_docx_text(rf)
                
            # Parse resume
            profile = parse_resume(text)
            
            # Semantic Matching
            jd_skills = jd_json.get("required_skills", [])
            candidate_skills = profile.get("skills", [])
            similarity = calculate_skills_similarity(jd_skills, candidate_skills)
            
            # Score candidate
            scores = score_candidate(jd_json, profile, similarity)
            
            results.append({
                "name": profile.get("name", "Unknown Candidate"),
                "file": rf.name,
                "scores": scores,
                "profile": profile
            })
            
        progress_bar.progress((i + 1) / len(resume_files))

    # 3. Rank Candidates
    ranked = rank_candidates(results)

    # 4. Results Table
    st.subheader("Shortlist Results")
    for rank, cand in enumerate(ranked, 1):
        score = cand["scores"].get("total_score", 0)
        rec = cand["scores"].get("recommendation", "")
        
        with st.expander(f"#{rank}  {cand['name']}  |  Score: {score}/10  |  {rec}"):
            st.json(cand["scores"])
            
            # HR Override section
            st.markdown("---")
            st.markdown("#### HR Override")
            override_col1, override_col2 = st.columns(2)
            with override_col1:
                new_score = st.number_input(f"New Score for {cand['name']}", min_value=0.0, max_value=10.0, value=float(score), key=f"score_{rank}")
            with override_col2:
                reason = st.text_input(f"Reason for override", key=f"reason_{rank}")
            
            if st.button(f"Save Override for {cand['name']}", key=f"btn_{rank}"):
                override_data = {
                    "candidate": cand["name"],
                    "original_score": score,
                    "overridden_score": new_score,
                    "reason": reason
                }
                
                # Save to overrides.json
                data_dir = os.path.join(os.path.dirname(__file__), "data")
                os.makedirs(data_dir, exist_ok=True)
                overrides_file = os.path.join(data_dir, "overrides.json")
                
                existing_overrides = []
                if os.path.exists(overrides_file):
                    with open(overrides_file, "r") as f:
                        try:
                            existing_overrides = json.load(f)
                        except json.JSONDecodeError:
                            pass
                            
                existing_overrides.append(override_data)
                
                with open(overrides_file, "w") as f:
                    json.dump(existing_overrides, f, indent=4)
                    
                st.success("Override saved successfully!")

    # 5. HTML Report Download
    html = generate_html_report(ranked, jd_json)
    st.download_button("Download Report", data=html, file_name="shortlist_report.html", mime="text/html")

elif run_button:
    st.warning("Please upload both a Job Description and at least one Resume.")

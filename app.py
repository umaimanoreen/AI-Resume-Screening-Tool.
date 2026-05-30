import streamlit as st
import os
import tempfile
from nlp_engine import rank_resumes

# Set page configuration
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load custom CSS for beautiful animated theme
def load_css():
    try:
        with open("style.css", "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except Exception as e:
        st.warning("Could not load custom CSS.")

load_css()

# Header
st.markdown("<h1>✨ AI Resume Screening & Ranking Tool</h1>", unsafe_allow_html=True)

st.markdown("""
<div style='text-align: center; margin-bottom: 2rem; color: #cbd5e1;'>
    Upload a Job Description and multiple resumes to magically find the best candidates using NLP & Machine Learning.
</div>
""", unsafe_allow_html=True)

# Main layout
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### 📝 Job Description")
    job_description = st.text_area(
        "Paste the Job Description here:",
        height=300,
        placeholder="e.g. We are looking for a Software Engineer with experience in Python, React, and Machine Learning..."
    )

with col2:
    st.markdown("### 📄 Upload Resumes")
    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX, or TXT files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

# Process Button
if st.button("🚀 Analyze & Rank Resumes"):
    if not job_description.strip():
        st.error("Please enter a Job Description.")
    elif not uploaded_files:
        st.error("Please upload at least one resume.")
    else:
        with st.spinner("✨ AI is analyzing resumes... Please wait."):
            # Create a temporary directory to save uploaded files for parsing
            with tempfile.TemporaryDirectory() as temp_dir:
                resume_data = []
                
                for uploaded_file in uploaded_files:
                    # Save file temporarily
                    temp_file_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(temp_file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Add to list (filename, path, is_path=True)
                    resume_data.append((uploaded_file.name, temp_file_path, True))
                
                # Rank resumes
                ranked_df, jd_skills = rank_resumes(job_description, resume_data)
                
        # Display Results
        st.markdown("---")
        st.markdown("## 🏆 Ranked Candidates")
        
        if not jd_skills:
            st.warning("⚠️ No specific skills detected in the Job Description based on our database.")
        else:
            skills_html = "".join([f"<span class='skill-tag'>{skill}</span>" for skill in jd_skills])
            st.markdown(f"**Required Skills Detected:** {skills_html}", unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)

        if not ranked_df.empty:
            for index, row in ranked_df.iterrows():
                # Beautiful card for each candidate
                with st.container():
                    col_score, col_details = st.columns([1, 4])
                    
                    with col_score:
                        st.markdown(f"""
                        <div style="text-align: center; padding: 20px;">
                            <div style="font-size: 1.2rem; color: #cbd5e1;">Rank #{index + 1}</div>
                            <div class="score-badge">{row['Final_Match_Score']:.1f}%</div>
                            <div style="font-size: 0.9rem; color: #94a3b8;">Match Score</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    with col_details:
                        st.markdown(f"### {row['Filename']}")
                        
                        matched_skills = row['Matched_Skills']
                        if matched_skills:
                            m_skills_html = "".join([f"<span class='skill-tag' style='background: rgba(16, 185, 129, 0.2); border-color: #10b981; color: #34d399;'>{s}</span>" for s in matched_skills])
                            st.markdown(f"**Matched Skills:** {m_skills_html}", unsafe_allow_html=True)
                        else:
                            st.markdown("**Matched Skills:** None found")
                            
                        with st.expander("Show extracted text preview"):
                            st.text(row['Clean_Text'][:500] + "...")
                    
                    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
                    
        else:
            st.error("No resumes could be processed.")

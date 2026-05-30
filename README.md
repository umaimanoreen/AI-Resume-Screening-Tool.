# ✨ AI Resume Screening & Ranking Tool

An Artificial Intelligence-powered web application that automates the resume screening process. It uses Natural Language Processing (NLP) and Machine Learning techniques to extract text from resumes (PDF, DOCX, TXT), analyze the candidate's skills, and rank them against a specific Job Description (JD) using TF-IDF and Cosine Similarity.

## 🚀 Features
- **Multi-Format Support**: Upload resumes in PDF, DOCX, or TXT formats.
- **Skill Extraction**: Identifies and extracts key skills from both the Job Description and the uploaded resumes.
- **AI Scoring Engine**: Calculates an objective match score (0-100%) using a hybrid approach of Keyword Matching and TF-IDF Cosine Similarity.
- **Ranked Dashboard**: Automatically sorts candidates from highest to lowest match score.
- **Beautiful UI**: Modern, glassmorphism-styled UI with animated gradients built on top of Streamlit.

## 🛠️ Technology Stack
- **Language**: Python
- **Frontend**: Streamlit (with Custom CSS)
- **NLP & Text Processing**: spaCy (`en_core_web_sm`), Python `re`
- **Machine Learning**: scikit-learn (`TfidfVectorizer`, `cosine_similarity`)
- **Document Parsing**: `pdfplumber`, `python-docx`
- **Data Manipulation**: `pandas`, `numpy`

## ⚙️ Installation & Usage

1. **Clone the repository** (if not already done).
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```
3. **Run the Application**:
   ```bash
   streamlit run app.py
   ```
4. **Usage**:
   - Paste the target Job Description in the text area.
   - Upload multiple resumes in the file uploader.
   - Click "Analyze & Rank Resumes" to view the sorted results.

## 👥 Contributors
Developed as a project for the Artificial Intelligence course (SE3812).
- UMAIMA NOREEN
- SAWAIRA HAMID
- ESHAL RAFIQ

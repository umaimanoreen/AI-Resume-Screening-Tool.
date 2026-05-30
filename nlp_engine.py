import os
import re
import spacy
import pdfplumber
import docx
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Predefined list of common skills
SKILLS_DB = [
    "python", "java", "c++", "c", "c#", "javascript", "typescript", "react", "angular", "vue",
    "node.js", "express", "django", "flask", "fastapi", "spring boot", "ruby on rails", "php",
    "laravel", "sql", "mysql", "postgresql", "mongodb", "nosql", "aws", "azure", "gcp",
    "docker", "kubernetes", "jenkins", "git", "github", "gitlab", "agile", "scrum",
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch",
    "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn", "data analysis", "data science",
    "artificial intelligence", "streamlit", "html", "css", "tailwind", "bootstrap", "linux"
]

def extract_text_from_pdf(file_path):
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {e}")
    return text

def extract_text(file_path):
    """Detects file type and extracts text."""
    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    elif file_path.lower().endswith(".txt"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"Error reading TXT {file_path}: {e}")
            return ""
    else:
        return ""

def preprocess_text(text):
    """Cleans and lemmatizes text."""
    # Lowercase and remove special characters
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    
    # NLP processing
    doc = nlp(text)
    
    cleaned_tokens = []
    for token in doc:
        if not token.is_stop and not token.is_punct and not token.is_space:
            cleaned_tokens.append(token.lemma_)
            
    return " ".join(cleaned_tokens)

def extract_skills(text):
    """Extracts skills from text based on predefined SKILLS_DB."""
    text_lower = text.lower()
    found_skills = set()
    for skill in SKILLS_DB:
        # Use regex for exact word match
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            found_skills.add(skill)
    return list(found_skills)

def rank_resumes(job_description, resume_files):
    """
    Ranks resumes against a job description.
    resume_files is a list of tuples: (filename, file_content_or_path, is_path)
    """
    jd_clean = preprocess_text(job_description)
    jd_skills = extract_skills(job_description)
    
    results = []
    
    # Extract text and preprocess for all resumes
    corpus = [jd_clean]
    
    for filename, file_data, is_path in resume_files:
        if is_path:
            raw_text = extract_text(file_data)
        else:
            # If it's passed as a stream/bytes from streamlit, we will handle that before this function
            # Assume file_data here is already raw text if is_path is False
            raw_text = file_data
            
        clean_text = preprocess_text(raw_text)
        corpus.append(clean_text)
        
        res_skills = extract_skills(raw_text)
        
        # Calculate skill match percentage
        matched_skills = set(res_skills).intersection(set(jd_skills))
        skill_score = (len(matched_skills) / len(jd_skills) * 100) if jd_skills else 0
        
        results.append({
            "Filename": filename,
            "Clean_Text": clean_text,
            "Extracted_Skills": res_skills,
            "Matched_Skills": list(matched_skills),
            "Skill_Score": skill_score
        })
        
    # Calculate TF-IDF Cosine Similarity
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)
    
    # The first row is the JD, the rest are resumes
    cosine_similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    
    for i, res in enumerate(results):
        # Convert cosine similarity to 0-100 scale
        tfidf_score = cosine_similarities[i] * 100
        
        # Weighted Final Score: 60% TF-IDF, 40% Skills Match
        final_score = (tfidf_score * 0.6) + (res["Skill_Score"] * 0.4)
        
        res["TF_IDF_Score"] = tfidf_score
        res["Final_Match_Score"] = final_score

    # Convert to DataFrame and sort by Final Score
    df = pd.DataFrame(results)
    if not df.empty:
        df = df.sort_values(by="Final_Match_Score", ascending=False).reset_index(drop=True)
    
    return df, jd_skills

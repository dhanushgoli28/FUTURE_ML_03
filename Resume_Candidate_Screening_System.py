import pandas as pd
import numpy as np
import re
import string

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import nltk
from nltk.corpus import stopwords

nltk.download('stopwords')

stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'\d+', '', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return " ".join(words)

def extract_skills(text, skills_list):
    found_skills = []
    for skill in skills_list:
        if skill.lower() in text.lower():
            found_skills.append(skill)
    return list(set(found_skills))

resumes = [
    "Python developer with experience in machine learning and data analysis using pandas and numpy",
    "Frontend web developer skilled in HTML CSS JavaScript React and UI design",
    "Data scientist with Python NLP deep learning machine learning and statistics",
    "Software engineer with Java Spring Boot and backend development experience",
    "AI engineer with Python deep learning computer vision and NLP experience"
]

job_description = """
We are looking for a Data Scientist with strong skills in Python,
Machine Learning, NLP, and Data Analysis. Experience with deep learning is a plus.
"""

skills_list = [
    "python", "machine learning", "data analysis",
    "nlp", "deep learning", "react", "java",
    "spring boot", "html", "css", "javascript",
    "statistics", "computer vision", "pandas", "numpy"
]

resumes_cleaned = [preprocess_text(r) for r in resumes]
job_cleaned = preprocess_text(job_description)

vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(resumes_cleaned + [job_cleaned])

similarity_scores = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])
scores = similarity_scores.flatten()

ranked_candidates = sorted(
    list(enumerate(scores)),
    key=lambda x: x[1],
    reverse=True
)

print("\nCandidate Ranking:\n")

for rank, (idx, score) in enumerate(ranked_candidates, start=1):
    print(f"Rank {rank}: Candidate {idx+1}")
    print(f"Resume: {resumes[idx]}")
    print(f"Match Score: {score:.3f}")
    print("-" * 50)

print("\nSkill Gap Analysis:\n")

job_skills = extract_skills(job_description, skills_list)

print("Job Required Skills:", job_skills)
print("\n")

for i, resume in enumerate(resumes):
    resume_skills = extract_skills(resume, skills_list)
    matched_skills = list(set(job_skills) & set(resume_skills))
    missing_skills = list(set(job_skills) - set(resume_skills))

    print(f"Candidate {i+1}")
    print("Matched Skills :", matched_skills)
    print("Missing Skills :", missing_skills)
    print("-" * 50)

results = []

for idx, score in enumerate(scores):
    resume_skills = extract_skills(resumes[idx], skills_list)
    matched_skills = list(set(job_skills) & set(resume_skills))
    missing_skills = list(set(job_skills) - set(resume_skills))

    results.append({
        "Candidate": idx + 1,
        "Score": score,
        "Matched Skills": ", ".join(matched_skills),
        "Missing Skills": ", ".join(missing_skills)
    })

df_results = pd.DataFrame(results)
df_results = df_results.sort_values(by="Score", ascending=False)

print("\nFinal Ranked Table:\n")
print(df_results)

df_results.to_csv("candidate_ranking_results.csv", index=False)

print("\nResults saved to candidate_ranking_results.csv")

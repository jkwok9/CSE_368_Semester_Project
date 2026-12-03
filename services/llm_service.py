import requests
import json
from typing import TypedDict


class ResumeReview(TypedDict):
    overall_assessment: str
    matching_skills: list[str]
    missing_qualifications: list[str]
    relevant_experience: list[str]
    recommendations: list[str]
    suggested_keywords: list[str]
    match_score: int
    score_explanation: str


def get_response(prompt):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
        )

    except requests.exceptions.RequestException:
        raise ConnectionError("Ollama is unavailable.")

    if response.status_code != 200:
        raise ConnectionError("Could not get a response from the model.")

    return response.json()["response"]


def analyze_resume(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Provide both a resume and a job description.")

    prompt = f"""
    
Analyze the following resume based on the job description.

Resume:
{resume_text}

Job description:
{job_description}

Perform the following tasks and return the results as a JSON object:

- overall_assessment (string): Overall assessment of the resume.
- matching_skills (list of strings): Include skills matching the job requirements.
- missing_qualifications (list of strings): Include missing or unclear qualifications.
- relevant_experience (list of strings): Include relevant work experience and projects.
- recommendations (list of strings): Include recommendations for improving the resume.
- suggested_keywords (list of strings): Suggest keywords that could improve the resume.
- match_score (integer): Assign a match score between 0 and 100 based on how well the resume matches the job requirements. Give more importance to required qualifications than preferred qualifications.
- score_explanation (string): Explain the reasons for the assigned match score.


Do not invent requirements that are not in the job description.
Do not invent skills, qualifications or experience that are not in the resume.
Use empty lists when there are no items.
Return only valid JSON.
"""

    response = get_response(prompt)
    result = json.loads(response)

    return validate_response(result)

def validate_response(result):
    if type(result) != dict:
        raise ValueError("Invalid response.")

    required_items = [
        "overall_assessment",
        "matching_skills",
        "missing_qualifications",
        "relevant_experience",
        "recommendations",
        "suggested_keywords",
        "match_score",
        "score_explanation"
    ]

    for item in required_items:
        if item not in result:
            raise ValueError("Missing field: " + item)

    if type(result["match_score"]) != int:
        raise ValueError("Invalid score type.")

    if not 0 <= result["match_score"] <= 100:
        raise ValueError("Invalid score.")

    return result
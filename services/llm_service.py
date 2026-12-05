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
You are a resume reviewer.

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
- match_score (integer): Assign a match score between 0 and 100 based on how well the resume matches the job requirements.
- score_explanation (string): Explain the reasons for the assigned match score.

Use the following guidelines to assign the match score:

95-100: Meets all required qualifications and most preferred qualifications.
85-94: Meets all or nearly all required qualifications.
65-84: Meets most required qualifications but lacks some important qualifications.
45-64: Meets some required qualifications but lacks several important qualifications.
20-44: Meets few required qualifications.
0-19: Meets very few or none of the required qualifications.


Missing important required qualifications, such as education,
technical skills or minimum work experience, should significantly
reduce the score.

Missing preferred qualifications should have only a small impact
on the score.

Do not give a high score based only on matching technical skills
while ignoring missing education or experience requirements.

Evaluate all job requirements before assigning the score.
Distinguish between required and preferred qualifications.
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

def improve_resume(resume_text, job_description, selected_section):
# !!This promt has issues with showing sections seperately in the Resume Improvement Assistant. 
#     prompt = f"""
# You are a resume improvement assistant.

# Improve the selected section of the resume based on the job description.

# Resume:
# {resume_text}

# Job description:
# {job_description}

# Selected Section:
# {selected_section}

# Perform the following tasks and return the results as a JSON object:

# - original_section (string): Include only the original text of the selected section.
# - improved_section (string): Rewrite the selected section to better match the job requirements.
# - recommendations (list of strings): Suggest more improvements to the selected section.
# - suggested_keywords (list of strings): Suggest relevant keywords based on the job description.
# - explanation (string): Explain the changes made to the selected section.

# Use clear and professional language.
# Improve only the selected section.
# Preserve the original facts and meaning.
# Do not invent skills, qualifications, or experience.
# Do not add information that is not in the original section.
# Suggest additional information separately and only if applicable.

# If the selected section does not exist, return empty strings
# for original_section and improved_section and provide recommendations.

# Use empty lists when there are no items.
# Return only valid JSON.
# """

    prompt = f"""
You are a resume improvement assistant.

Improve the selected section of the resume based on the job description.

Resume:
{resume_text}

Job description:
{job_description}

Selected section:
{selected_section}

Return the results as a JSON object using the following structure:

{{
    "original_section": "Original text of the selected section",
    "improved_section": "Rewritten version of the selected section",
    "recommendations": ["Suggestion for further improvement"],
    "suggested_keywords": ["Relevant keyword"],
    "explanation": "Explanation of the changes made"
}}

Replace the example values with actual results based on the
provided resume, job description and selected section.

Follow these instructions:

- original_section: Copy only the selected section from the resume.
  Stop when the next resume section begins.
- improved_section: Rewrite the selected section to better match
  the job requirements.
- recommendations: Suggest further improvements to the selected section.
- suggested_keywords: Suggest relevant keywords that match both
  the candidate's qualifications and the job description.
- explanation: Explain how the selected section was improved.

Keep all five fields separate.
Do not include recommendations, keywords or explanations
inside the original or improved section.

Use clear and professional language.
Improve only the selected section.
Preserve the original facts and meaning.
Do not invent skills, qualifications or experience.
Do not add information that is not in the original section.
Suggest additional information separately and only if applicable.

If the selected section exists, provide both its original
and improved versions.

If the selected section does not exist, return empty strings
for original_section and improved_section and provide recommendations.

Include all five fields in the response.
Use empty lists only when there are no relevant items.
Do not copy the example values.
Return only valid JSON.
"""


    response = get_response(prompt)
    result = json.loads(response)

    return validate_assistant_response(result)

def validate_assistant_response(result):
    if type(result) != dict:
        raise ValueError("Invalid response.")

    required_items = [
        "original_section",
        "improved_section",
        "recommendations",
        "suggested_keywords",
        "explanation"
    ]

    for item in required_items:
        if item not in result:
            raise ValueError("Missing field: " + item)

    string_items = [
        "original_section",
        "improved_section",
        "explanation"
    ]

    for item in string_items:
        if type(result[item]) != str:
            raise ValueError("Invalid field type: " + item)

    list_items = [
        "recommendations",
        "suggested_keywords"
    ]

    for item in list_items:
        if type(result[item]) != list:
            raise ValueError("Invalid field type: " + item)

        for value in result[item]:
            if type(value) != str:
                raise ValueError("Invalid item type: " + item)

    return result
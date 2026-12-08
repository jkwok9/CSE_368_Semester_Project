# CSE_368_Semester_Project
Group 23's Semester Project

## Resume Reviewer

The Streamlit prototype accepts a resume and a job description through pasted text or PDF and TXT uploads. Right now, it only displays a fixed sample review and score so the we can try the interface before connecting Ollama.

## Run locally

In your IDE. Run these commands in the terminal after cloning the rep, which starts the app from the same terminal.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
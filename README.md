# TrustCheck AI — CandidateVerify Lite

An AI-assisted candidate verification tool built with **FastAPI**, **pdfplumber**, **GitHub REST API**, and **Google Gemini** to cross-verify resume claims against real public GitHub activity.

---

## What It Does

1. **Resume PDF Extraction (`resume_parser.py`)**: Extracts text from an uploaded PDF resume and detects technical skills using boundary-safe matching (`routes.py`).
2. **GitHub Profile Analysis (`github_analyzer.py`)**: Fetches public repositories via the GitHub REST API and tracks languages, descriptions, repository names, and **Original vs. Forked** repository counts.
3. **Skill Matching & Trust Scoring (`skill_matcher.py`)**:
   - Scores each claimed resume skill as **Strong**, **Medium**, **Weak**, or **No evidence** based on GitHub languages, repo names, and descriptions.
   - Flags unverified skills and profiles where forked repositories outnumber original repositories.
   - Calculates a transparent **Trust Score (0–100%)** combining skill evidence (80%) and repository originality (20%).
   - Checks candidate alignment against custom **Recruiter Preferences**.
4. **AI Summary & Interview Questions (`ai_helper.py`)**: Uses Google Gemini to generate a concise verification summary and targeted interview questions based on detected flags (with an automatic rule-based fallback if no API key is set).

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn
- **PDF Parsing:** `pdfplumber`
- **External APIs:** GitHub REST API (`requests`), Google Gemini (`google-generativeai`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript

---

## Project Structure

```
CandidateVerify-Lite/
├── main.py              # FastAPI app entry point & static frontend routes
├── routes.py            # /analyze API endpoint & skill extraction
├── resume_parser.py     # PDF text extraction via pdfplumber
├── github_analyzer.py   # GitHub REST API integration
├── skill_matcher.py     # Evidence scoring, fork detection & Trust Score
├── ai_helper.py         # Gemini summary & interview questions (with fallback)
├── config.py            # Environment configuration (.env)
├── index.html           # Web UI
├── style.css            # Styling
├── script.js            # Frontend API fetch & rendering
└── requirements.txt     # Python dependencies
```

---

## How to Run Locally

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Configure .env for Gemini AI summaries
copy .env.example .env

# 4. Start the server
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

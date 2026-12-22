import re
import traceback

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from resume_parser import extract_skills_from_pdf
from github_analyzer import analyze_github_profile, GitHubAnalysisError
from skill_matcher import match_skills
from ai_helper import generate_summary, generate_interview_questions

router = APIRouter()

COMMON_SKILLS = [
    "Python",
    "JavaScript",
    "TypeScript",
    "Java",
    "C++",
    "React",
    "Node.js",
    "FastAPI",
    "Django",
    "Flask",
    "HTML",
    "CSS",
    "Tailwind CSS",
    "SQL",
    "PostgreSQL",
    "MongoDB",
    "Machine Learning",
    "Deep Learning",
    "Pandas",
    "NumPy",
    "TensorFlow",
    "PyTorch",
    "Docker",
    "Git",
    "AWS",
    "REST API",
]


def extract_matching_skills(resume_text: str) -> list[str]:
    """Match skills cleanly using word boundaries so e.g. 'Java' does not match 'JavaScript'."""
    matched = []
    for skill in COMMON_SKILLS:
        escaped = re.escape(skill)
        pattern = rf"(?<![a-zA-Z0-9]){escaped}(?![a-zA-Z0-9])"
        if re.search(pattern, resume_text, flags=re.IGNORECASE):
            matched.append(skill)
    return matched


@router.post("/analyze")
async def analyze_candidate(
    resume: UploadFile = File(...),
    github_username: str = Form(...),
    recruiter_preferences: str = Form(""),
):
    try:
        is_pdf = (
            resume.content_type == "application/pdf"
            or (resume.filename and resume.filename.lower().endswith(".pdf"))
        )
        if not is_pdf:
            raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

        resume_text = await extract_skills_from_pdf(resume)
        resume_skills = extract_matching_skills(resume_text)
        preferences = [item.strip() for item in recruiter_preferences.split(",") if item.strip()]

        github_data = analyze_github_profile(github_username)
        evidence, flags, desired_match, trust_score, trust_label, repo_stats = match_skills(
            resume_skills, github_data, preferences, resume_text
        )

        summary = generate_summary(
            resume_skills, evidence, flags, preferences, trust_score, trust_label
        )
        interview_questions = generate_interview_questions(flags)

        return JSONResponse(
            content={
                "candidate": github_username.strip(),
                "trust_score": trust_score,
                "trust_label": trust_label,
                "repo_stats": repo_stats,
                "resume_skills": resume_skills,
                "github_evidence": evidence,
                "flags": flags,
                "desired_match": desired_match,
                "summary": summary,
                "interview_questions": interview_questions,
            }
        )
    except HTTPException:
        raise
    except GitHubAnalysisError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(exc))

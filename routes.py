import traceback

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from .resume_parser import extract_skills_from_pdf
from .github_analyzer import analyze_github_profile
from .skill_matcher import match_skills
from .ai_helper import generate_summary, generate_interview_questions

router = APIRouter()

COMMON_SKILLS = [
    "Python",
    "React",
    "Java",
    "SQL",
    "Machine Learning",
    "FastAPI",
    "Django",
]

@router.post("/analyze")
async def analyze_candidate(
    resume: UploadFile = File(...),
    github_username: str = Form(...),
    recruiter_preferences: str = Form(""),
):
    try:
        if resume.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

        resume_text = await extract_skills_from_pdf(resume)
        resume_skills = [skill for skill in COMMON_SKILLS if skill.lower() in resume_text.lower()]
        preferences = [item.strip() for item in recruiter_preferences.split(",") if item.strip()]

        github_data = analyze_github_profile(github_username)
        evidence, flags, desired_match = match_skills(resume_skills, github_data, preferences, resume_text)

        summary = generate_summary(resume_skills, evidence, flags, preferences)
        interview_questions = generate_interview_questions(flags)

        return JSONResponse(
            content={
                "candidate": github_username,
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
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(exc))

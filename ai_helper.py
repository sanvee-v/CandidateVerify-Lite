import re
from config import AI_MODEL, API_KEY


def _call_gemini(prompt: str) -> str:
    """Call Google Gemini API using the installed SDK."""
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured in .env")

    # Try new google-genai SDK first, fallback to google-generativeai
    try:
        from google import genai

        client = genai.Client(api_key=API_KEY)
        response = client.models.generate_content(model=AI_MODEL, contents=prompt)
        return (response.text or "").strip()
    except ImportError:
        pass

    try:
        import google.generativeai as genai

        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel(AI_MODEL)
        response = model.generate_content(prompt)
        return (response.text or "").strip()
    except ImportError as exc:
        raise RuntimeError("Google Generative AI library is not installed.") from exc


def _make_basic_summary(resume_skills, evidence, flags, trust_score=None, trust_label=None, reason=None):
    """Fallback rule-based summary when Gemini API key is missing or unavailable."""
    lines = ["Candidate Verification Summary:"]
    if trust_score is not None:
        lines.append(f"Trust Score: {trust_score}% ({trust_label})")
    lines.append(f"Resume Skills: {', '.join(resume_skills) if resume_skills else 'None'}")
    for skill, result in evidence.items():
        lines.append(f"- {skill}: {result}")
    if flags:
        lines.append("\nFlags:")
        lines.extend(f"- {flag}" for flag in flags)
    if reason:
        lines.append(f"\nNote (Rule-based summary used): {reason}")
    return "\n".join(lines)


def _clean_markdown(text: str) -> str:
    if not text:
        return text

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"^\s*[\*\-#]+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)
    return text.strip()


def generate_summary(
    resume_skills,
    evidence,
    flags,
    recruiter_preferences=None,
    trust_score=None,
    trust_label=None,
):
    if API_KEY:
        prompt = (
            "Create a concise candidate verification summary based on the resume skills, "
            "GitHub evidence, trust score, recruiter preferences, and any flags. "
            "Format the result as short clear bullet points or short paragraphs.\n"
            f"Trust Score: {trust_score}% ({trust_label})\n"
            f"Resume skills: {', '.join(resume_skills) if resume_skills else 'None'}\n"
            f"Evidence: {evidence}\n"
            f"Preferences: {', '.join(recruiter_preferences) if recruiter_preferences else 'None'}\n"
            f"Flags: {flags if flags else 'None'}"
        )
        try:
            return _clean_markdown(_call_gemini(prompt))
        except Exception as exc:
            return _make_basic_summary(resume_skills, evidence, flags, trust_score, trust_label, str(exc))

    return _make_basic_summary(resume_skills, evidence, flags, trust_score, trust_label)


def generate_interview_questions(flags):
    if API_KEY:
        prompt = (
            "Generate a short list of 3-5 targeted technical interview questions "
            "(just list each question on a new line without extra intro text) "
            f"for a candidate based on the following verification flags: {flags if flags else 'General full-stack and GitHub project discussion'}"
        )
        try:
            answer = _call_gemini(prompt)
            cleaned_lines = [
                _clean_markdown(item).strip()
                for item in answer.split("\n")
                if _clean_markdown(item).strip()
            ]
            return cleaned_lines if cleaned_lines else [_clean_markdown(answer)]
        except Exception:
            pass

    # Fallback interview questions if API key is missing or fails
    if flags:
        return [
            f"Can you walk us through a real project demonstrating: {flag}?"
            for flag in flags[:3]
        ]
    return [
        "Walk us through your most challenging original GitHub project and your architectural choices.",
        "How do you test and structure your code in production projects?",
    ]

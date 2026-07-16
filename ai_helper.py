from .config import AI_MODEL, API_KEY


def _call_gemini(prompt: str) -> str:
    try:
        try:
            import google.genai as genai
        except ImportError:
            import google.generativeai as genai
    except ImportError as exc:
        raise RuntimeError("Google Generative AI library is not installed.") from exc

    if not API_KEY:
        raise RuntimeError("Gemini API key is not configured.")

    try:
        genai.configure(api_key=API_KEY)
    except Exception:
        import os

        os.environ.setdefault("GENAI_API_KEY", API_KEY)

    try:
        # prefer the modern client API when present
        if hasattr(genai, "client") and hasattr(genai.client, "Client"):
            Client = genai.client.Client
            client = Client(api_key=API_KEY)
            if hasattr(client, "chats") and hasattr(client.chats, "create"):
                # create a chat (with optional structured history) then send the prompt
                history = None
                try:
                    if hasattr(genai, 'types') and hasattr(genai.types, 'Part') and hasattr(genai.types, 'Content'):
                        part = genai.types.Part(text=prompt)
                        content = genai.types.Content(parts=[part], role="user")
                        history = [content]
                except Exception:
                    history = None
                if history is None:
                    history = [{"role": "user", "content": prompt}]

                chat = client.chats.create(model=AI_MODEL, history=history)
                # send the prompt as a message on the chat to get a response
                resp = chat.send_message(prompt)
                # extract text from the GenerateContentResponse
                if hasattr(resp, 'candidates') and resp.candidates:
                    cand = resp.candidates[0]
                    if hasattr(cand, 'content') and cand.content:
                        content = cand.content
                        if isinstance(content, (list, tuple)):
                            first = content[0]
                        elif hasattr(content, 'parts') and content.parts:
                            first = content.parts[0]
                        else:
                            first = content
                        text = getattr(first, 'text', None) or getattr(first, 'content', None) or str(first)
                        return str(text).strip()
                    text = getattr(cand, 'message', None) or getattr(cand, 'content', None)
                    if text:
                        return str(text).strip()
                # fallback: try `.output` or string repr
                out = getattr(resp, 'output', None)
                if out:
                    return str(out)
                return str(resp)

        if hasattr(genai, "TextGeneration"):
            client = genai.TextGeneration()
            response = client.generate(model=AI_MODEL, prompt=prompt, temperature=0.2)
            if hasattr(response, "candidates") and response.candidates:
                return response.candidates[0].content.strip()
            return getattr(response, "text", str(response)).strip()

        if hasattr(genai, "generate_text"):
            response = genai.generate_text(model=AI_MODEL, prompt=prompt, temperature=0.2)
            return getattr(response, "text", str(response)).strip()

        if hasattr(genai, "generate"):
            response = genai.generate(model=AI_MODEL, prompt=prompt, temperature=0.2)
            return getattr(response, "text", str(response)).strip()

        raise RuntimeError("No compatible Gemini client method found on google.genai/generativeai package")
    except Exception as exc:
        raise RuntimeError(exc) from exc


def _call_ai(prompt: str) -> str:
    try:
        return _call_gemini(prompt)
    except Exception as exc:
        raise RuntimeError(f"AI provider error: {exc}") from exc


def _make_basic_summary(resume_skills, evidence, flags, reason=None):
    lines = ["Candidate verification summary:"]
    lines.append(f"Resume skills: {', '.join(resume_skills) if resume_skills else 'None'}")
    for skill, result in evidence.items():
        lines.append(f"{skill}: {result}")
    if flags:
        lines.append("Flags:")
        lines.extend(flags)
    if reason:
        lines.append("")
        lines.append(f"AI summary unavailable: {reason}")
    return "\n".join(lines)


def _clean_markdown(text: str) -> str:
    if not text:
        return text

    import re

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"^\s*[\*\-#]+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)
    return text.strip()


def generate_summary(resume_skills, evidence, flags, recruiter_preferences=None):
    if API_KEY:
        prompt = (
            "Create a concise candidate verification summary based on the resume skills, "
            "GitHub evidence, recruiter preferences, and any flags. Format the result as bullet points or short paragraphs.\n"
            f"Resume skills: {', '.join(resume_skills) if resume_skills else 'None'}\n"
            f"Evidence: {evidence}\n"
            f"Preferences: {', '.join(recruiter_preferences) if recruiter_preferences else 'None'}\n"
            f"Flags: {flags if flags else 'None'}"
        )
        try:
            return _clean_markdown(_call_ai(prompt))
        except Exception as exc:
            return _make_basic_summary(resume_skills, evidence, flags, str(exc))

    return _make_basic_summary(resume_skills, evidence, flags)


def generate_interview_questions(flags):
    if API_KEY:
        prompt = (
            "Generate a short list of interview questions(just list question without any additional information and text) for a candidate based on the following flags: "
            f"{flags if flags else 'No flags provided'}"
        )
        try:
            answer = _call_ai(prompt)
            cleaned_lines = []
            for item in answer.split("\n"):
                stripped = _clean_markdown(item).strip()
                if stripped:
                    cleaned_lines.append(stripped)
            if cleaned_lines:
                return cleaned_lines
            return [_clean_markdown(answer)]
        except Exception:
            return []

    return []

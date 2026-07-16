def match_skills(resume_skills, github_data, recruiter_preferences=None, resume_text=""):
    evidence = {}
    flags = []
    recruiter_preferences = recruiter_preferences or []

    language_set = {lang.lower() for lang in github_data.get("languages", []) if lang}
    descriptions = " ".join(desc.lower() for desc in github_data.get("descriptions", []) if desc)
    repo_names = " ".join(repo.get("name", "").lower() for repo in github_data.get("repos", []))
    resume_lower = resume_text.lower()

    for skill in resume_skills:
        lower_skill = skill.lower()
        score = 0
        if lower_skill in language_set:
            score += 2
        if lower_skill in descriptions:
            score += 1
        if lower_skill in repo_names:
            score += 1

        if score >= 3:
            evidence[skill] = "Strong evidence"
        elif score == 2:
            evidence[skill] = "Medium evidence"
        elif score == 1:
            evidence[skill] = "Weak evidence"
        else:
            evidence[skill] = "No evidence"

        if evidence[skill] == "No evidence":
            flags.append(f"{skill} listed in resume but no matching GitHub evidence found")
        elif evidence[skill] == "Weak evidence":
            flags.append(f"{skill} listed in resume but only weak GitHub evidence found")

    if not resume_skills:
        flags.append("No skills were extracted from the resume.")

    desired_match = {
        "preferences": recruiter_preferences,
        "matches": {},
        "overall": "No recruiter preferences provided.",
    }

    if recruiter_preferences:
        found_count = 0
        for pref in recruiter_preferences:
            low_pref = pref.lower()
            found_resume = low_pref in resume_lower
            found_github = low_pref in descriptions or low_pref in repo_names

            if found_resume and found_github:
                status = "Found in resume and GitHub"
            elif found_resume:
                status = "Found in resume only"
            elif found_github:
                status = "Found on GitHub only"
            else:
                status = "No evidence found"

            if found_resume or found_github:
                found_count += 1

            desired_match["matches"][pref] = status

        if found_count == len(recruiter_preferences):
            desired_match["overall"] = "Desired candidate profile matches all requested preferences."
        elif found_count > 0:
            desired_match["overall"] = "Desired candidate profile partially matches requested preferences."
        else:
            desired_match["overall"] = "No requested preferences were found in the candidate resume or GitHub profile."

    return evidence, flags, desired_match

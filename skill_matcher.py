def match_skills(resume_skills, github_data, recruiter_preferences=None, resume_text=""):
    evidence = {}
    flags = []
    recruiter_preferences = recruiter_preferences or []

    language_set = {lang.lower() for lang in github_data.get("languages", []) if lang}
    descriptions = " ".join(desc.lower() for desc in github_data.get("descriptions", []) if desc)
    repo_names = " ".join(repo.get("name", "").lower() for repo in github_data.get("repos", []))
    resume_lower = resume_text.lower()

    original_repos = github_data.get("original", 0)
    forked_repos = github_data.get("forked", 0)
    total_repos = original_repos + forked_repos

    total_skill_points = 0

    for skill in resume_skills:
        lower_skill = skill.lower()
        score = 0
        if lower_skill in language_set:
            score += 2
        if lower_skill in descriptions:
            score += 1
        if lower_skill in repo_names:
            score += 1

        # Cap per-skill score at 3 for consistent percentage calculation
        capped_score = min(score, 3)
        total_skill_points += capped_score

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
        flags.append("No common technical skills were extracted from the resume.")

    # Check original vs forked repositories to detect copy-paste profiles
    if total_repos == 0:
        flags.append("Candidate has no public GitHub repositories.")
    elif forked_repos > original_repos:
        flags.append(
            f"Majority of GitHub repositories are forked ({forked_repos} forked vs {original_repos} original)"
        )

    # Simple Trust Score (0-100%): 80% from skill evidence + 20% from original repo ratio
    skill_pct = (total_skill_points / (len(resume_skills) * 3)) * 80 if resume_skills else 0
    originality_pct = (original_repos / total_repos) * 20 if total_repos > 0 else 0
    trust_score = max(0, min(100, round(skill_pct + originality_pct)))

    if trust_score >= 70:
        trust_label = "High Trust"
    elif trust_score >= 40:
        trust_label = "Moderate Trust"
    else:
        trust_label = "Low Trust"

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
            found_github = low_pref in descriptions or low_pref in repo_names or low_pref in language_set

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

    repo_stats = {
        "total": total_repos,
        "original": original_repos,
        "forked": forked_repos,
    }

    return evidence, flags, desired_match, trust_score, trust_label, repo_stats

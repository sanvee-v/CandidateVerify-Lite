const form = document.getElementById("analyze-form");
const submitButton = document.getElementById("submit-button");
const loading = document.getElementById("loading");
const results = document.getElementById("results");
const trustOverview = document.getElementById("trust-overview");
const resumeSkills = document.getElementById("resume-skills");
const githubEvidence = document.getElementById("github-evidence");
const flags = document.getElementById("flags");
const desiredMatch = document.getElementById("desired-match");
const summary = document.getElementById("summary");
const interviewQuestions = document.getElementById("interview-questions");

const API_BASE = window.location.protocol.startsWith("http")
  ? ""
  : "http://127.0.0.1:8000";

form.addEventListener("submit", (event) => {
  event.preventDefault();
});

submitButton.addEventListener("click", async () => {
  if (!form.reportValidity()) {
    return;
  }

  loading.classList.remove("hidden");
  results.classList.add("hidden");

  const formData = new FormData(form);
  try {
    const response = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(errorText || response.statusText);
    }

    const data = await response.json();
    loading.classList.add("hidden");
    results.classList.remove("hidden");

    trustOverview.dataset.title = "Verification Score";
    resumeSkills.dataset.title = "Resume skills";
    githubEvidence.dataset.title = "GitHub evidence";
    flags.dataset.title = "Flags";
    desiredMatch.dataset.title = "Desired profile";
    summary.dataset.title = "Summary";
    interviewQuestions.dataset.title = "Interview questions";

    const scoreClass =
      data.trust_score >= 70
        ? "trust-high"
        : data.trust_score >= 40
        ? "trust-medium"
        : "trust-low";

    trustOverview.innerHTML = `<strong>Candidate Trust Score</strong>
      <div class="trust-row">
        <span class="trust-badge ${scoreClass}">${data.trust_score}% · ${data.trust_label}</span>
        <span class="repo-stats">GitHub Repos: ${data.repo_stats.original} Original · ${data.repo_stats.forked} Forked (${data.repo_stats.total} Total)</span>
      </div>`;

    resumeSkills.innerHTML = `<strong>Resume Skills</strong><p>${data.resume_skills.join(", ") || "None"}</p>`;

    githubEvidence.innerHTML = `<strong>GitHub Evidence</strong>
      <ul>${Object.entries(data.github_evidence)
        .map(([skill, evidence]) => `<li><span class="skill-chip">${skill}</span> ${evidence}</li>`)
        .join("")}</ul>`;

    flags.innerHTML = `<strong>Flags</strong>
      ${
        data.flags.length
          ? `<ul>${data.flags.map((flag) => `<li>${flag}</li>`).join("")}</ul>`
          : "<p>No red flags detected.</p>"
      }`;

    desiredMatch.innerHTML = `<strong>Desired profile</strong>
      <p>${data.desired_match.overall}</p>
      <ul>${Object.entries(data.desired_match.matches)
        .map(([skill, status]) => `<li><span class="skill-chip">${skill}</span> ${status}</li>`)
        .join("")}</ul>`;

    summary.innerHTML = `<strong>Summary</strong><pre>${data.summary}</pre>`;
    interviewQuestions.innerHTML = `<strong>Interview Questions</strong>
      <ol>${data.interview_questions.map((question) => `<li>${question.replace(/^[\s\d\.*#]+/, "").trim()}</li>`).join("")}</ol>`;
  } catch (error) {
    loading.classList.add("hidden");
    alert(`Failed to analyze candidate: ${error.message}`);
  }
});

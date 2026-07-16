const form = document.getElementById("analyze-form");
const submitButton = document.getElementById("submit-button");
const loading = document.getElementById("loading");
const results = document.getElementById("results");
const resumeSkills = document.getElementById("resume-skills");
const githubEvidence = document.getElementById("github-evidence");
const flags = document.getElementById("flags");
const desiredMatch = document.getElementById("desired-match");
const summary = document.getElementById("summary");
const interviewQuestions = document.getElementById("interview-questions");

form.addEventListener("submit", (event) => {
  event.preventDefault();
});

submitButton.addEventListener("click", async () => {
  loading.classList.remove("hidden");
  results.classList.add("hidden");

  const formData = new FormData(form);
  try {
    const response = await fetch("http://127.0.0.1:8000/analyze", {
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

    resumeSkills.dataset.title = 'Resume skills';
    githubEvidence.dataset.title = 'GitHub evidence';
    flags.dataset.title = 'Flags';
    desiredMatch.dataset.title = 'Desired profile';
    summary.dataset.title = 'Summary';
    interviewQuestions.dataset.title = 'Interview questions';

    resumeSkills.innerHTML = `<strong>Resume Skills</strong><p>${data.resume_skills.join(", ") || "None"}</p>`;

    githubEvidence.innerHTML = `<strong>GitHub Evidence</strong>
      <ul>${Object.entries(data.github_evidence)
        .map(([skill, evidence]) => `<li><span class="skill-chip">${skill}</span> ${evidence}</li>`)
        .join("")}</ul>`;

    flags.innerHTML = `<strong>Flags</strong>
      <ul>${data.flags.map((flag) => `<li>${flag}</li>`).join("")}</ul>`;

    desiredMatch.innerHTML = `<strong>Desired profile</strong>
      <p>${data.desired_match.overall}</p>
      <ul>${Object.entries(data.desired_match.matches)
        .map(([skill, status]) => `<li><span class="skill-chip">${skill}</span> ${status}</li>`)
        .join("")}</ul>`;

    summary.innerHTML = `<strong>Summary</strong><pre>${data.summary}</pre>`;
    interviewQuestions.innerHTML = `<strong>Interview Questions</strong>
      <ol>${data.interview_questions.map((question) => `<li>${question.replace(/^[\s\d\.*#]+/, '').trim()}</li>`).join("")}</ol>`;
  } catch (error) {
    loading.classList.add("hidden");
    alert(`Failed to analyze candidate: ${error.message}`);
  }
});

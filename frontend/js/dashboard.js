/**
 * AI Resume Analyzer - Dashboard JavaScript
 * Displays analysis results with charts and visualizations
 */

// ============================================
// Global Variables
// ============================================
let analysisResults = null;
let resumeData = null;
let jdData = null;
let skillsChart = null;

// ============================================
// Initialize Dashboard
// ============================================
document.addEventListener("DOMContentLoaded", function () {
  console.log("📊 Dashboard initialized");

  loadAnalysisResults();
  initializeDashboardEvents();
});

// ============================================
// Load Analysis Results
// ============================================
function loadAnalysisResults() {
  // Get results from sessionStorage
  const resultsStr = sessionStorage.getItem("analysisResults");
  const resumeStr = sessionStorage.getItem("resumeData");
  const jdStr = sessionStorage.getItem("jdData");

  if (!resultsStr) {
    showEmptyDashboard();
    return;
  }

  // if (!resultsStr) {
  //   showError("No analysis results found. Please analyze your resume first.");
  //   setTimeout(() => {
  //     window.location.href = "index.html";
  //   }, 2000);
  //   return;
  // }

  try {
    analysisResults = JSON.parse(resultsStr);
    resumeData = JSON.parse(resumeStr);
    jdData = JSON.parse(jdStr);

    console.log("Analysis Results:", analysisResults);

    // Display all sections
    displayOverallScore();
    displaySkillsAnalysis();
    displayExperienceAnalysis();
    displayResumeTips();
    displayCourseRecommendations();
    displayCareerPaths();
    displayActionPlan();
  } catch (error) {
    console.error("Error loading results:", error);
    showError("Error loading results. Please try again.");
  }
}

function showEmptyDashboard() {
  // Hide all dashboard sections
  document.querySelectorAll(".dashboard-section").forEach((section) => {
    section.style.display = "none";
  });
  // In the showEmptyDashboard function, also update sidebar
  document.getElementById("quickMatchScore").textContent = "--";
  document.getElementById("quickMatchLevel").textContent = "No Analysis";
  document.getElementById("quickSkillsMatched").textContent = "0/0";
  // Show empty state message
  const mainContent = document.querySelector(".dashboard-main");
  const emptyState = document.createElement("div");
  emptyState.innerHTML = `
        <div style="text-align: center; padding: 4rem 2rem;">
            <i class="fas fa-chart-line" style="font-size: 4rem; color: #9ca3af; margin-bottom: 2rem;"></i>
            <h2>No Analysis Yet</h2>
            <p style="color: #6b7280; margin-bottom: 2rem;">Upload your resume and job description to get started with AI-powered analysis.</p>
            <a href="index.html#upload" class="btn-primary" style="margin-right: 1rem;">
                <i class="fas fa-plus"></i> Start New Analysis
            </a>
            <a href="history.html" class="btn-outline">
                <i class="fas fa-history"></i> View History
            </a>
        </div>
    `;

  if (mainContent) {
    mainContent.appendChild(emptyState);
  }
}

// ============================================
// Display Overall Score
// ============================================
function displayOverallScore() {
  const matchResults = analysisResults.match_results;
  const finalScore = matchResults.final_percentage;
  const matchLevel = matchResults.match_level;
  const recommendation = matchResults.recommendation;

  // Update score display
  document.getElementById("overallScore").textContent = Math.round(finalScore);
  document.getElementById("matchLevel").textContent = matchLevel;
  document.getElementById("matchRecommendation").textContent = recommendation;

  // Quick stats in sidebar
  document.getElementById("quickMatchScore").textContent = `${Math.round(
    finalScore
  )}%`;
  document.getElementById("quickMatchLevel").textContent = matchLevel;

  const skillsMatched = matchResults.breakdown.skills.details.matched_count;
  const totalSkills = matchResults.breakdown.skills.details.total_jd_skills;
  document.getElementById(
    "quickSkillsMatched"
  ).textContent = `${skillsMatched}/${totalSkills}`;

  // Animate circular progress
  animateCircularProgress(finalScore);

  // Update breakdown bars
  updateBreakdownBars(matchResults.breakdown);

  const atsAnalysis = analysisResults.match_results.ats_analysis;
  if (atsAnalysis) {
    displayATSAnalysis(atsAnalysis);
  }

  // Set color based on score
  const scoreCircle = document.getElementById("scoreCircle");
  if (finalScore >= 80) {
    scoreCircle.style.stroke = "#10b981"; // Green
  } else if (finalScore >= 60) {
    scoreCircle.style.stroke = "#f59e0b"; // Yellow
  } else {
    scoreCircle.style.stroke = "#ef4444"; // Red
  }
}

function animateCircularProgress(percentage) {
  const circle = document.getElementById("scoreCircle");
  const circumference = 2 * Math.PI * 90; // radius = 90
  const offset = circumference - (percentage / 100) * circumference;

  circle.style.strokeDashoffset = offset;
}

function updateBreakdownBars(breakdown) {
  // Skills
  const skillsContribution = breakdown.skills.contribution;
  document.getElementById(
    "skillsProgress"
  ).style.width = `${skillsContribution}%`;
  document.getElementById("skillsScore").textContent = `${Math.round(
    skillsContribution
  )}%`;

  // Experience
  const expContribution = breakdown.experience.contribution;
  document.getElementById(
    "experienceProgress"
  ).style.width = `${expContribution}%`;
  document.getElementById("experienceScore").textContent = `${Math.round(
    expContribution
  )}%`;

  // Education
  const eduContribution = breakdown.education.contribution;
  document.getElementById(
    "educationProgress"
  ).style.width = `${eduContribution}%`;
  document.getElementById("educationScore").textContent = `${Math.round(
    eduContribution
  )}%`;

  // Semantic
  const semContribution = breakdown.semantic.contribution;
  document.getElementById(
    "semanticProgress"
  ).style.width = `${semContribution}%`;
  document.getElementById("semanticScore").textContent = `${Math.round(
    semContribution
  )}%`;
}

// ============================================
// Display Skills Analysis
// ============================================
function displaySkillsAnalysis() {
  const skillsDetails = analysisResults.match_results.breakdown.skills.details;
  const categoryMatch = analysisResults.match_results.category_match;

  // Matched Skills
  const matchedSkillsContainer = document.getElementById("matchedSkills");
  matchedSkillsContainer.innerHTML = "";

  if (skillsDetails.matched_skills.length > 0) {
    skillsDetails.matched_skills.forEach((skill) => {
      const badge = document.createElement("span");
      badge.className = "skill-badge skill-matched";
      badge.innerHTML = `<i class="fas fa-check"></i> ${skill}`;
      matchedSkillsContainer.appendChild(badge);
    });
  } else {
    matchedSkillsContainer.innerHTML = "<p>No matching skills found</p>";
  }

  // Missing Skills
  const missingSkillsContainer = document.getElementById("missingSkills");
  missingSkillsContainer.innerHTML = "";

  if (skillsDetails.missing_skills.length > 0) {
    skillsDetails.missing_skills.forEach((skill) => {
      const badge = document.createElement("span");
      badge.className = "skill-badge skill-missing";
      badge.innerHTML = `<i class="fas fa-times"></i> ${skill}`;
      missingSkillsContainer.appendChild(badge);
    });
  } else {
    missingSkillsContainer.innerHTML =
      "<p>No missing skills - Perfect match! 🎉</p>";
  }

  // Create skills chart
  createSkillsChart(categoryMatch);
}

function createSkillsChart(categoryMatch) {
  const ctx = document.getElementById("skillsChart");
  if (!ctx) return;

  // Prepare data
  const categories = Object.keys(categoryMatch);
  const matchedCounts = categories.map(
    (cat) => categoryMatch[cat].matched_count
  );
  const requiredCounts = categories.map(
    (cat) => categoryMatch[cat].required_count
  );

  // Destroy existing chart if any
  if (skillsChart) {
    skillsChart.destroy();
  }

  // Create chart
  skillsChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: categories,
      datasets: [
        {
          label: "Matched Skills",
          data: matchedCounts,
          backgroundColor: "rgba(16, 185, 129, 0.6)",
          borderColor: "rgba(16, 185, 129, 1)",
          borderWidth: 2,
        },
        {
          label: "Required Skills",
          data: requiredCounts,
          backgroundColor: "rgba(99, 102, 241, 0.6)",
          borderColor: "rgba(99, 102, 241, 1)",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            stepSize: 1,
          },
        },
      },
      plugins: {
        legend: {
          position: "top",
        },
        title: {
          display: false,
        },
      },
    },
  });
}

// ============================================
// Display Experience Analysis
// ============================================
function displayExperienceAnalysis() {
  const expDetails = analysisResults.match_results.breakdown.experience.details;

  document.getElementById(
    "userExperience"
  ).textContent = `${expDetails.resume_years} years`;
  document.getElementById(
    "requiredExperience"
  ).textContent = `${expDetails.required_years} years`;

  // Determine experience level
  const jdExpRequired = jdData.experience_required;
  document.getElementById("experienceLevel").textContent = jdExpRequired.level;

  // Status
  const statusContainer = document.getElementById("experienceStatus");
  if (expDetails.meets_requirement) {
    statusContainer.innerHTML = `
            <div style="color: #10b981; display: flex; align-items: center; gap: 0.5rem;">
                <i class="fas fa-check-circle"></i>
                <span>${expDetails.message}</span>
            </div>
        `;
  } else {
    statusContainer.innerHTML = `
            <div style="color: #ef4444; display: flex; align-items: center; gap: 0.5rem;">
                <i class="fas fa-exclamation-circle"></i>
                <span>${expDetails.message}</span>
            </div>
        `;
  }
}

// ============================================
// Display Resume Tips
// ============================================
function displayResumeTips() {
  const tips = analysisResults.suggestions.resume_tips;
  const tipsContainer = document.getElementById("resumeTips");

  tipsContainer.innerHTML = "";

  tips.forEach((tip) => {
    const tipCard = document.createElement("div");
    tipCard.className = "card";
    tipCard.style.padding = "1.5rem";
    tipCard.innerHTML = `
            <div style="display: flex; align-items: start; gap: 1rem;">
                <div style="font-size: 1.5rem;">${tip.substring(0, 2)}</div>
                <p style="margin: 0;">${tip.substring(2)}</p>
            </div>
        `;
    tipsContainer.appendChild(tipCard);
  });
}

// ============================================
// Display Course Recommendations
// ============================================
function displayCourseRecommendations() {
  const courses = analysisResults.suggestions.courses;
  const coursesContainer = document.getElementById("coursesGrid");

  coursesContainer.innerHTML = "";

  if (courses.length === 0) {
    coursesContainer.innerHTML =
      "<p>Great! You have all the required skills.</p>";
    return;
  }

  courses.forEach((course) => {
    const courseCard = document.createElement("div");
    courseCard.className = "card";
    courseCard.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                <h4 style="margin: 0;">${course.skill}</h4>
                <span style="background: ${
                  course.priority === "High" ? "#ef4444" : "#f59e0b"
                }; color: white; padding: 0.25rem 0.75rem; border-radius: 1rem; font-size: 0.875rem;">
                    ${course.priority}
                </span>
            </div>
            <h3 style="color: #6366f1; margin-bottom: 0.5rem;">${
              course.course_name
            }</h3>
            <div style="display: flex; gap: 1rem; margin-bottom: 1rem; color: #6b7280; font-size: 0.875rem;">
                <span><i class="fas fa-graduation-cap"></i> ${
                  course.platform
                }</span>
                <span><i class="fas fa-clock"></i> ${course.duration}</span>
                <span><i class="fas fa-signal"></i> ${course.level}</span>
            </div>
            <button class="btn-primary" onclick="window.open('https://www.google.com/search?q=${encodeURIComponent(
              course.course_name
            )}', '_blank')">
                <i class="fas fa-external-link-alt"></i> View Course
            </button>
        `;
    coursesContainer.appendChild(courseCard);
  });
}

// ============================================
// Display Career Paths
// ============================================
function displayCareerPaths() {
  const careers = analysisResults.suggestions.alternative_roles;
  const careersContainer = document.getElementById("careersGrid");

  careersContainer.innerHTML = "";

  careers.forEach((career) => {
    const careerCard = document.createElement("div");
    careerCard.className = "card";

    // Determine color based on match percentage
    let matchColor = "#ef4444";
    if (career.match_percentage >= 70) matchColor = "#10b981";
    else if (career.match_percentage >= 50) matchColor = "#f59e0b";

    careerCard.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h3 style="margin: 0;">${career.role}</h3>
                <div style="font-size: 1.5rem; font-weight: 700; color: ${matchColor};">
                    ${Math.round(career.match_percentage)}%
                </div>
            </div>
            <div style="margin-bottom: 1rem;">
                <p style="color: #6b7280; margin-bottom: 0.5rem;">
                    <i class="fas fa-dollar-sign"></i> ${career.avg_salary}
                </p>
                <p style="color: #6b7280;">
                    <i class="fas fa-chart-line"></i> Demand: ${career.demand}
                </p>
            </div>
            <div style="margin-bottom: 1rem;">
                <strong>Skills Needed (${career.skills_needed}):</strong>
                <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem;">
                    ${career.missing_skills
                      .slice(0, 3)
                      .map(
                        (skill) =>
                          `<span style="background: #fee2e2; color: #991b1b; padding: 0.25rem 0.75rem; border-radius: 1rem; font-size: 0.875rem;">${skill}</span>`
                      )
                      .join("")}
                    ${
                      career.missing_skills.length > 3
                        ? `<span style="color: #6b7280; font-size: 0.875rem;">+${
                            career.missing_skills.length - 3
                          } more</span>`
                        : ""
                    }
                </div>
            </div>
        `;
    careersContainer.appendChild(careerCard);
  });
}

// ============================================
// Display Action Plan
// ============================================
function displayActionPlan() {
  const actionPlan = analysisResults.suggestions.action_plan;

  document.getElementById("immediateAction").textContent = actionPlan.immediate;
  document.getElementById("shortTermAction").textContent =
    actionPlan.short_term;
  document.getElementById("longTermAction").textContent = actionPlan.long_term;
}

// ============================================
// Dashboard Events
// ============================================
function initializeDashboardEvents() {
  // New Analysis Button
  const newAnalysisBtn = document.getElementById("newAnalysisBtn");
  if (newAnalysisBtn) {
    newAnalysisBtn.addEventListener("click", () => {
      sessionStorage.clear();
      window.location.href = "index.html";
    });
  }

  // Download Report Button
  const downloadBtn = document.getElementById("downloadReportBtn");
  if (downloadBtn) {
    downloadBtn.addEventListener("click", downloadReport);
  }

  // Smooth scroll for navigation
  document.querySelectorAll(".nav-list a").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const targetId = link.getAttribute("href");
      document.querySelector(targetId).scrollIntoView({ behavior: "smooth" });
    });
  });
}

// ============================================
// Download Report (Basic Implementation)
// ============================================
function downloadReport() {
  const reportContent = generateReportContent();

  const blob = new Blob([reportContent], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `Resume_Analysis_Report_${
    new Date().toISOString().split("T")[0]
  }.txt`;
  a.click();
  URL.revokeObjectURL(url);

  if (window.resumeAnalyzer) {
    window.resumeAnalyzer.showNotification(
      "Report downloaded successfully!",
      "success"
    );
  }
}

function displayATSAnalysis(atsData) {
  // Update ATS score in sidebar if exists
  const atsScoreElement = document.getElementById("quickATSScore");
  if (atsScoreElement) {
    atsScoreElement.textContent = `${atsData.overall_score}%`;
  }

  // Find or create ATS section in dashboard
  let atsSection = document.getElementById("ats-section");
  if (!atsSection) {
    // Create ATS section after skills section
    const skillsSection = document.getElementById("skills-section");
    if (skillsSection) {
      atsSection = document.createElement("section");
      atsSection.className = "dashboard-section";
      atsSection.id = "ats-section";
      skillsSection.parentNode.insertBefore(
        atsSection,
        skillsSection.nextSibling
      );
    }
  }

  if (atsSection) {
    atsSection.innerHTML = `
            <div class="section-header">
                <h2><i class="fas fa-robot"></i> ATS Compatibility Analysis</h2>
                <p>How well your resume works with Applicant Tracking Systems</p>
            </div>

            <div class="card">
                <div class="ats-score-display">
                    <div class="ats-score-circle">
                        <div class="ats-score-number" style="color: ${
                          atsData.level_color
                        };">
                            ${atsData.overall_score}%
                        </div>
                        <div class="ats-score-level">${atsData.ats_level}</div>
                    </div>
                    
                    <div class="ats-breakdown">
                        <h4>Score Breakdown</h4>
                        <div class="ats-breakdown-item">
                            <span>Format Compatibility</span>
                            <span>${
                              atsData.detailed_scores.format_score
                            }/25</span>
                        </div>
                        <div class="ats-breakdown-item">
                            <span>Keyword Optimization</span>
                            <span>${
                              atsData.detailed_scores.keyword_score
                            }/30</span>
                        </div>
                        <div class="ats-breakdown-item">
                            <span>Structure & Sections</span>
                            <span>${
                              atsData.detailed_scores.structure_score
                            }/25</span>
                        </div>
                        <div class="ats-breakdown-item">
                            <span>Readability</span>
                            <span>${
                              atsData.detailed_scores.readability_score
                            }/20</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="grid-2">
                <div class="card">
                    <h3><i class="fas fa-exclamation-triangle"></i> ATS Issues Found</h3>
                    <div class="ats-issues">
                        ${
                          atsData.issues.length > 0
                            ? atsData.issues
                                .map(
                                  (issue) => `
                                <div class="ats-issue ${issue.severity}">
                                    <i class="fas fa-${
                                      issue.severity === "high"
                                        ? "times-circle"
                                        : "exclamation-circle"
                                    }"></i>
                                    <span>${issue.issue}</span>
                                </div>
                            `
                                )
                                .join("")
                            : '<p style="color: #10b981;"><i class="fas fa-check-circle"></i> No major ATS issues found!</p>'
                        }
                    </div>
                </div>

                <div class="card">
                    <h3><i class="fas fa-lightbulb"></i> ATS Recommendations</h3>
                    <div class="ats-recommendations">
                        ${atsData.recommendations
                          .map(
                            (rec) => `
                            <div class="ats-recommendation">
                                <i class="fas fa-arrow-right"></i>
                                <span>${rec}</span>
                            </div>
                        `
                          )
                          .join("")}
                    </div>
                </div>
            </div>
        `;
  }
}

function generateReportContent() {
  const matchResults = analysisResults.match_results;
  const suggestions = analysisResults.suggestions;

  return `
AI RESUME ANALYZER - ANALYSIS REPORT
Generated: ${new Date().toLocaleString()}
=====================================================

OVERALL MATCH SCORE: ${Math.round(matchResults.final_percentage)}%
Match Level: ${matchResults.match_level}

RECOMMENDATION:
${matchResults.recommendation}

=====================================================
SKILLS ANALYSIS
=====================================================

Matched Skills (${matchResults.breakdown.skills.details.matched_count}):
${matchResults.breakdown.skills.details.matched_skills.join(", ")}

Missing Skills (${matchResults.breakdown.skills.details.missing_count}):
${matchResults.breakdown.skills.details.missing_skills.join(", ")}

=====================================================
RESUME IMPROVEMENT TIPS
=====================================================

${suggestions.resume_tips.map((tip, i) => `${i + 1}. ${tip}`).join("\n")}

=====================================================
RECOMMENDED COURSES
=====================================================

${suggestions.courses
  .map(
    (course, i) =>
      `${i + 1}. ${course.course_name}
   Skill: ${course.skill}
   Platform: ${course.platform}
   Duration: ${course.duration}
   Priority: ${course.priority}
`
  )
  .join("\n")}

=====================================================
ALTERNATIVE CAREER PATHS
=====================================================

${suggestions.alternative_roles
  .map(
    (role, i) =>
      `${i + 1}. ${role.role} (${Math.round(role.match_percentage)}% match)
   Salary: ${role.avg_salary}
   Demand: ${role.demand}
   Skills Needed: ${role.missing_skills.slice(0, 5).join(", ")}
`
  )
  .join("\n")}

=====================================================
End of Report
`;
}

// ============================================
// Helper Functions
// ============================================
function showError(message) {
  const errorDiv = document.createElement("div");
  errorDiv.style.cssText =
    "position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background: white; padding: 2rem; border-radius: 0.5rem; box-shadow: 0 10px 25px rgba(0,0,0,0.1); text-align: center; z-index: 9999;";
  errorDiv.innerHTML = `
        <i class="fas fa-exclamation-circle" style="font-size: 3rem; color: #ef4444; margin-bottom: 1rem;"></i>
        <p style="font-size: 1.125rem; color: #1f2937;">${message}</p>
    `;
  document.body.appendChild(errorDiv);
}

/**
 * AI Resume Analyzer - Main JavaScript
 * Handles UI interactions, file uploads, and API calls
 */

// ============================================
// Configuration
// ============================================
const API_BASE_URL = "http://localhost:5000/api";

// Global state
let currentUser = null;
let authToken = localStorage.getItem("authToken") || null;
let resumeData = null;
let jdData = null;

// ============================================
// DOM Elements
// ============================================
const elements = {
  // Modals
  loginModal: document.getElementById("loginModal"),
  registerModal: document.getElementById("registerModal"),

  // Buttons
  loginBtn: document.getElementById("loginBtn"),
  registerBtn: document.getElementById("registerBtn"),
  closeLoginModal: document.getElementById("closeLoginModal"),
  closeRegisterModal: document.getElementById("closeRegisterModal"),
  switchToRegister: document.getElementById("switchToRegister"),
  switchToLogin: document.getElementById("switchToLogin"),

  // Forms
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),

  // File inputs
  resumeInput: document.getElementById("resumeInput"),
  jdInput: document.getElementById("jdInput"),
  jdText: document.getElementById("jdText"),

  // Analyze
  analyzeBtn: document.getElementById("analyzeBtn"),
  loadingSpinner: document.getElementById("loadingSpinner"),

  // File names
  resumeFileName: document.getElementById("resumeFileName"),
  jdFileName: document.getElementById("jdFileName"),
};

// ============================================
// Initialize Application
// ============================================
document.addEventListener("DOMContentLoaded", function () {
  console.log("🚀 AI Resume Analyzer initialized");

  initializeEventListeners();
  initializeTabs();
  checkAuthentication();
});

// ============================================
// Event Listeners
// ============================================
function initializeEventListeners() {
  // Modal controls
  if (elements.loginBtn) {
    elements.loginBtn.addEventListener("click", () => openModal("login"));
  }

  if (elements.registerBtn) {
    elements.registerBtn.addEventListener("click", () => openModal("register"));
  }

  if (elements.closeLoginModal) {
    elements.closeLoginModal.addEventListener("click", () =>
      closeModal("login")
    );
  }

  if (elements.closeRegisterModal) {
    elements.closeRegisterModal.addEventListener("click", () =>
      closeModal("register")
    );
  }

  if (elements.switchToRegister) {
    elements.switchToRegister.addEventListener("click", (e) => {
      e.preventDefault();
      closeModal("login");
      openModal("register");
    });
  }

  if (elements.switchToLogin) {
    elements.switchToLogin.addEventListener("click", (e) => {
      e.preventDefault();
      closeModal("register");
      openModal("login");
    });
  }

  // Close modal when clicking outside
  window.addEventListener("click", (e) => {
    if (e.target === elements.loginModal) closeModal("login");
    if (e.target === elements.registerModal) closeModal("register");
  });

  // Forms
  if (elements.loginForm) {
    elements.loginForm.addEventListener("submit", handleLogin);
  }

  if (elements.registerForm) {
    elements.registerForm.addEventListener("submit", handleRegister);
  }

  // File uploads
  if (elements.resumeInput) {
    elements.resumeInput.addEventListener("change", handleResumeUpload);
  }

  if (elements.jdInput) {
    elements.jdInput.addEventListener("change", handleJDUpload);
  }

  // Analyze button
  if (elements.analyzeBtn) {
    elements.analyzeBtn.addEventListener("click", handleAnalysis);
  }

  // Other buttons
  const getStartedBtn = document.getElementById("getStartedBtn");
  if (getStartedBtn) {
    getStartedBtn.addEventListener("click", () => {
      document.getElementById("upload").scrollIntoView({ behavior: "smooth" });
    });
  }

  const learnMoreBtn = document.getElementById("learnMoreBtn");
  if (learnMoreBtn) {
    learnMoreBtn.addEventListener("click", () => {
      document
        .getElementById("how-it-works")
        .scrollIntoView({ behavior: "smooth" });
    });
  }
}

// ============================================
// Modal Functions
// ============================================
function openModal(type) {
  if (type === "login") {
    elements.loginModal.classList.add("active");
  } else if (type === "register") {
    elements.registerModal.classList.add("active");
  }
}

function closeModal(type) {
  if (type === "login") {
    elements.loginModal.classList.remove("active");
  } else if (type === "register") {
    elements.registerModal.classList.remove("active");
  }
}

// ============================================
// Authentication Functions
// ============================================
async function handleLogin(e) {
  e.preventDefault();

  const email = document.getElementById("loginEmail").value;
  const password = document.getElementById("loginPassword").value;

  try {
    showLoading("Logging in...");

    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    const data = await response.json();

    if (response.ok) {
      authToken = data.access_token;
      currentUser = data.user;
      localStorage.setItem("authToken", authToken);

      showNotification("Login successful!", "success");
      // Store user name for display
      localStorage.setItem("userName", data.user.full_name || data.user.email);
      closeModal("login");
      updateUIForAuthenticatedUser();
    } else {
      showNotification(data.error || "Login failed", "error");
    }
  } catch (error) {
    showNotification("Network error. Please try again.", "error");
    console.error("Login error:", error);
  } finally {
    hideLoading();
  }
}

// async function handleRegister(e) {
//   e.preventDefault();

//   const fullName = document.getElementById("registerName").value;
//   const email = document.getElementById("registerEmail").value;
//   const password = document.getElementById("registerPassword").value;

//   try {
//     showLoading("Creating account...");

//     const response = await fetch(`${API_BASE_URL}/auth/register`, {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({ full_name: fullName, email, password }),
//     });

//     const data = await response.json();

//     if (response.ok) {
//       showNotification(
//         "Account created successfully! Please login.",
//         "success"
//       );
//       closeModal("register");
//       openModal("login");
//     } else {
//       showNotification(data.error || "Registration failed", "error");
//     }
//   } catch (error) {
//     showNotification("Network error. Please try again.", "error");
//     console.error("Register error:", error);
//   } finally {
//     hideLoading();
//   }
// }

// Update handleRegister function
async function handleRegister(e) {
  e.preventDefault();

  const fullName = document.getElementById("registerName").value;
  const email = document.getElementById("registerEmail").value;
  const password = document.getElementById("registerPassword").value;

  try {
    showLoading("Creating account...");

    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ full_name: fullName, email, password }),
    });

    const data = await response.json();

    if (response.ok && data.requires_verification) {
      document.getElementById("verificationEmail").value = email;
      closeModal("register");
      document.getElementById("verificationModal").classList.add("active");
      showNotification("Check your email for verification code!", "success");
    } else if (response.ok) {
      showNotification("Account created! Please login.", "success");
      closeModal("register");
      openModal("login");
    } else {
      showNotification(data.error || "Registration failed", "error");
    }
  } catch (error) {
    showNotification("Network error", "error");
  } finally {
    hideLoading();
  }
}

// Add verification handler
document
  .getElementById("verificationForm")
  ?.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("verificationEmail").value;
    const code = document.getElementById("verificationCode").value;

    try {
      const response = await fetch(`${API_BASE_URL}/auth/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, code }),
      });

      const data = await response.json();

      if (response.ok) {
        authToken = data.access_token;
        currentUser = data.user;
        localStorage.setItem("authToken", authToken);

        document.getElementById("verificationModal").classList.remove("active");
        showNotification("Email verified! Welcome!", "success");
        updateUIForAuthenticatedUser();
      } else {
        showNotification(data.error || "Invalid code", "error");
      }
    } catch (error) {
      showNotification("Network error", "error");
    }
  });

// Close verification modal
document
  .getElementById("closeVerificationModal")
  ?.addEventListener("click", () => {
    document.getElementById("verificationModal").classList.remove("active");
  });

function checkAuthentication() {
  if (authToken) {
    updateUIForAuthenticatedUser();
  }
}

function updateUIForAuthenticatedUser() {
  if (elements.loginBtn) {
    elements.loginBtn.style.display = "none";
  }
  if (elements.registerBtn) {
    elements.registerBtn.textContent = currentUser?.full_name || "Profile";
  }
}

// function updateUIForAuthenticatedUser() {
//   if (elements.loginBtn) {
//     elements.loginBtn.style.display = "none";
//   }
//   if (elements.registerBtn) {
//     elements.registerBtn.innerHTML = '<i class="fas fa-user"></i> Profile';
//     elements.registerBtn.onclick = () =>
//       (window.location.href = "profile.html");
//   }

//   // Add navigation links for logged in users
//   const navLinks = document.querySelector(".nav-links");
//   if (!document.getElementById("historyLink")) {
//     const historyLink = document.createElement("a");
//     historyLink.id = "historyLink";
//     historyLink.href = "history.html";
//     historyLink.innerHTML = '<i class="fas fa-history"></i> History';
//     navLinks.insertBefore(historyLink, elements.registerBtn);
//   }
// }

function logout() {
  authToken = null;
  currentUser = null;
  localStorage.removeItem("authToken");
  localStorage.removeItem("userName");
  location.reload();
}

// ============================================
// Tab Functions
// ============================================
function initializeTabs() {
  const tabButtons = document.querySelectorAll(".tab-btn");

  tabButtons.forEach((button) => {
    button.addEventListener("click", () => {
      const tabName = button.getAttribute("data-tab");

      // Remove active class from all buttons and contents
      document
        .querySelectorAll(".tab-btn")
        .forEach((btn) => btn.classList.remove("active"));
      document
        .querySelectorAll(".tab-content")
        .forEach((content) => content.classList.remove("active"));

      // Add active class to clicked button and corresponding content
      button.classList.add("active");
      document.getElementById(tabName).classList.add("active");
    });
  });
}

// ============================================
// File Upload Functions
// ============================================
async function handleResumeUpload(e) {
  const file = e.target.files[0];

  if (!file) return;

  // Show file name
  if (elements.resumeFileName) {
    elements.resumeFileName.textContent = file.name;
  }

  try {
    showLoading("Uploading resume...");

    const formData = new FormData();
    formData.append("resume", file);

    const response = await fetch(`${API_BASE_URL}/upload/resume`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (response.ok) {
      resumeData = data.data;
      showNotification("Resume uploaded successfully!", "success");
      console.log("Resume data:", resumeData);
    } else {
      showNotification(data.error || "Upload failed", "error");
    }
  } catch (error) {
    showNotification("Network error. Please try again.", "error");
    console.error("Resume upload error:", error);
  } finally {
    hideLoading();
  }
}

async function handleJDUpload(e) {
  const file = e.target.files[0];

  if (!file) return;

  // Show file name
  if (elements.jdFileName) {
    elements.jdFileName.textContent = file.name;
  }

  try {
    showLoading("Uploading job description...");

    const formData = new FormData();
    formData.append("jd", file);

    const response = await fetch(`${API_BASE_URL}/upload/jd`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (response.ok) {
      jdData = data.data;
      showNotification("Job description uploaded successfully!", "success");
      console.log("JD data:", jdData);
    } else {
      showNotification(data.error || "Upload failed", "error");
    }
  } catch (error) {
    showNotification("Network error. Please try again.", "error");
    console.error("JD upload error:", error);
  } finally {
    hideLoading();
  }
}

// ============================================
// Analysis Functions
// ============================================
async function handleAnalysis() {
  // Check if resume is uploaded
  if (!resumeData) {
    showNotification("Please upload your resume first", "error");
    return;
  }

  // Check if JD is provided (either file or text)
  if (!jdData && !elements.jdText?.value) {
    showNotification("Please provide a job description", "error");
    return;
  }

  // If JD is text, parse it first
  if (!jdData && elements.jdText?.value) {
    try {
      showLoading("Processing job description...");

      const response = await fetch(`${API_BASE_URL}/upload/jd`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ jd_text: elements.jdText.value }),
      });

      const data = await response.json();

      if (response.ok) {
        jdData = data.data;
      } else {
        showNotification(
          data.error || "Failed to process job description",
          "error"
        );
        hideLoading();
        return;
      }
    } catch (error) {
      showNotification("Network error. Please try again.", "error");
      hideLoading();
      return;
    }
  }

  // Perform analysis
  try {
    showLoading("Analyzing your resume... This may take a moment.");

    const response = await fetch(`${API_BASE_URL}/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(authToken && { Authorization: `Bearer ${authToken}` }),
      },
      body: JSON.stringify({
        resume_data: resumeData,
        jd_data: jdData,
      }),
    });

    const data = await response.json();

    if (response.ok) {
      // Store results in sessionStorage
      sessionStorage.setItem("analysisResults", JSON.stringify(data.results));
      sessionStorage.setItem("resumeData", JSON.stringify(resumeData));
      sessionStorage.setItem("jdData", JSON.stringify(jdData));

      showNotification("Analysis complete! Redirecting...", "success");

      // Redirect to dashboard
      setTimeout(() => {
        window.location.href = "dashboard.html";
      }, 1500);
    } else {
      showNotification(data.error || "Analysis failed", "error");
    }
  } catch (error) {
    showNotification("Network error. Please try again.", "error");
    console.error("Analysis error:", error);
  } finally {
    hideLoading();
  }
}

// ============================================
// UI Helper Functions
// ============================================
function showLoading(message = "Loading...") {
  if (elements.analyzeBtn) {
    elements.analyzeBtn.style.display = "none";
  }
  if (elements.loadingSpinner) {
    elements.loadingSpinner.classList.add("active");
    const spinnerText = elements.loadingSpinner.querySelector("span");
    if (spinnerText) spinnerText.textContent = message;
  }
}

function hideLoading() {
  if (elements.analyzeBtn) {
    elements.analyzeBtn.style.display = "inline-flex";
  }
  if (elements.loadingSpinner) {
    elements.loadingSpinner.classList.remove("active");
  }
}

function showNotification(message, type = "info") {
  // Create notification element
  const notification = document.createElement("div");
  notification.className = `notification notification-${type}`;
  notification.innerHTML = `
        <i class="fas fa-${
          type === "success"
            ? "check-circle"
            : type === "error"
            ? "exclamation-circle"
            : "info-circle"
        }"></i>
        <span>${message}</span>
    `;

  // Style
  Object.assign(notification.style, {
    position: "fixed",
    top: "20px",
    right: "20px",
    padding: "1rem 1.5rem",
    borderRadius: "0.5rem",
    backgroundColor:
      type === "success" ? "#10b981" : type === "error" ? "#ef4444" : "#3b82f6",
    color: "white",
    display: "flex",
    alignItems: "center",
    gap: "0.5rem",
    zIndex: 9999,
    animation: "slideIn 0.3s ease",
    boxShadow: "0 10px 15px -3px rgba(0, 0, 0, 0.1)",
  });

  document.body.appendChild(notification);

  // Remove after 4 seconds
  setTimeout(() => {
    notification.style.animation = "slideOut 0.3s ease";
    setTimeout(() => notification.remove(), 300);
  }, 4000);
}

// Add animation styles
const style = document.createElement("style");
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// ============================================
// Export for use in other files
// ============================================
window.resumeAnalyzer = {
  API_BASE_URL,
  authToken,
  showNotification,
  showLoading,
  hideLoading,
};

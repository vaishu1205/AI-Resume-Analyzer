# AI Resume Analyzer & Career Coach

## Project Overview

An intelligent web application that helps job seekers optimize their resumes using artificial intelligence. The system analyzes resumes against job descriptions, provides match scores, identifies skill gaps, and offers personalized career guidance to improve job application success rates.

**Problem Solved**: Job seekers often struggle to tailor their resumes to specific job requirements and don't know which skills they're missing or how ATS-friendly their resume is.

**Solution**: AI-powered analysis that provides instant feedback, match scores, missing skills identification, ATS compatibility scoring, and career recommendations.

## Key Features

- **Smart Resume Analysis** - Upload resume and get detailed skills extraction and experience analysis
- **Job Description Matching** - Compare resume against job requirements with AI-powered matching
- **Match Score Calculation** - Get percentage match with detailed breakdown (Skills 40%, Experience 20%, Education 15%, Semantic 25%)
- **ATS Compatibility Score** - Analyze how well your resume works with Applicant Tracking Systems
- **Missing Skills Identification** - See exactly which skills to add to improve your match
- **Career Suggestions** - Get personalized course recommendations and alternative career paths
- **Interactive Dashboard** - Visual charts and progress indicators for easy understanding
- **User Management** - Secure accounts with email verification and analysis history
- **Resume Tips** - Actionable advice to improve resume content and structure

## Tech Stack Used

**Backend (Python)**

- Flask - Web framework
- spaCy - Natural Language Processing
- Sentence Transformers - AI text embeddings
- scikit-learn - Machine Learning algorithms
- SQLAlchemy - Database management
- JWT - User authentication
- Flask-Mail - Email verification

**Frontend (JavaScript)**

- HTML5, CSS3, Vanilla JavaScript
- Chart.js - Data visualization
- Font Awesome - Icons
- Responsive design for mobile and desktop

**AI/ML Technologies**

- Natural Language Processing (NLP)
- Semantic similarity using cosine similarity
- Named Entity Recognition (NER)
- Text embeddings and vector analysis
- Pattern matching for skill extraction

## Project Flow

1. **User Registration** → Email verification → Account creation
2. **Resume Upload** → AI extracts skills, experience, education, contact info
3. **Job Description Input** → AI parses requirements, skills, experience needed
4. **AI Analysis Process** →
   - Skills matching and gap identification
   - Experience level comparison
   - Education requirement validation
   - Semantic similarity calculation
   - ATS compatibility analysis
5. **Results Dashboard** → Interactive charts showing match scores, missing skills, recommendations
6. **Career Guidance** → Course suggestions, alternative career paths, resume tips
7. **History Tracking** → Save and review past analyses

---

**Built with AI and Machine Learning to help job seekers succeed** 🚀

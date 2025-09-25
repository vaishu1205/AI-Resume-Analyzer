"""
Resume Parser Module
Extracts and structures information from resumes (PDF, DOCX, TXT)
"""

import re
import PyPDF2
import docx
import pdfplumber
from typing import Dict, List, Set
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.model.nlp_utils import nlp_processor
from data.skills_database import get_all_skills, SKILL_CATEGORIES

class ResumeParser:
    """Parse and extract structured data from resumes"""
    
    def __init__(self):
        """Initialize resume parser with skill database"""
        self.skills_db = get_all_skills()
        self.nlp = nlp_processor
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        
        try:
            # Try with pdfplumber first (better for complex PDFs)
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except:
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                print(f"Error reading PDF: {e}")
        
        return text
    
    def extract_text_from_docx(self, docx_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(docx_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error reading DOCX: {e}")
            return ""
    
    def extract_text_from_txt(self, txt_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(txt_path, 'r', encoding='utf-8') as file:
                return file.read()
        except:
            # Try different encoding
            try:
                with open(txt_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                print(f"Error reading TXT: {e}")
                return ""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from any supported file format"""
        file_extension = file_path.lower().split('.')[-1]
        
        if file_extension == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension in ['docx', 'doc']:
            return self.extract_text_from_docx(file_path)
        elif file_extension == 'txt':
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information (email, phone)"""
        return {
            'email': self.nlp.extract_email(text),
            'phone': self.nlp.extract_phone(text)
        }
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education information"""
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(Bachelor|B\.?S\.?|B\.?A\.?|B\.?Tech|B\.?E\.?)',
            r'(Master|M\.?S\.?|M\.?A\.?|M\.?Tech|M\.?E\.?|MBA)',
            r'(Ph\.?D\.?|Doctorate|Doctor)',
            r'(Associate|A\.?S\.?|A\.?A\.?)'
        ]
        
        # Education keywords
        education_keywords = ['university', 'college', 'institute', 'school', 'education']
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check if line contains degree or education keyword
            for pattern in degree_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    edu_entry = {
                        'degree': line.strip(),
                        'institution': '',
                        'year': ''
                    }
                    
                    # Try to find institution in nearby lines
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].strip()
                        if any(keyword in next_line.lower() for keyword in education_keywords):
                            edu_entry['institution'] = next_line
                    
                    # Extract year
                    years = re.findall(r'\b(19|20)\d{2}\b', line)
                    if years:
                        edu_entry['year'] = years[-1]
                    
                    if edu_entry['degree']:
                        education.append(edu_entry)
                    break
        
        return education
    
    def extract_experience_details(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience details"""
        experiences = []
        
        # Common job title indicators
        job_indicators = ['engineer', 'developer', 'manager', 'analyst', 'specialist', 
                         'consultant', 'architect', 'lead', 'senior', 'junior', 'intern']
        
        # Experience section indicators
        exp_headers = ['experience', 'work history', 'employment', 'professional experience']
        
        lines = text.split('\n')
        in_experience_section = False
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            # Check if we're in experience section
            if any(header in line_lower for header in exp_headers):
                in_experience_section = True
                continue
            
            # Check if line is likely a job title
            if in_experience_section and any(indicator in line_lower for indicator in job_indicators):
                exp_entry = {
                    'title': line.strip(),
                    'company': '',
                    'duration': ''
                }
                
                # Look for company and dates in nearby lines
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    # Check if it contains dates
                    if re.search(r'\b(19|20)\d{2}\b', next_line):
                        exp_entry['duration'] = next_line
                    else:
                        exp_entry['company'] = next_line
                
                if i + 2 < len(lines):
                    next_next_line = lines[i + 2].strip()
                    if re.search(r'\b(19|20)\d{2}\b', next_next_line) and not exp_entry['duration']:
                        exp_entry['duration'] = next_next_line
                
                if exp_entry['title']:
                    experiences.append(exp_entry)
        
        return experiences
    
    def extract_skills(self, text: str) -> Dict[str, any]:
        """Extract skills from resume"""
        # Clean text
        cleaned_text = self.nlp.clean_text(text)
        
        # Extract skills using pattern matching
        found_skills = self.nlp.extract_skills_pattern(cleaned_text, self.skills_db)
        
        # Categorize skills
        categorized = self.nlp.categorize_skills(found_skills)
        
        # Also get detailed categorization from skill database
        detailed_categories = {}
        for skill in found_skills:
            for category, skills_set in SKILL_CATEGORIES.items():
                if skill in skills_set:
                    if category not in detailed_categories:
                        detailed_categories[category] = []
                    detailed_categories[category].append(skill)
                    break
        
        return {
            'all_skills': list(found_skills),
            'categorized': categorized,
            'detailed_categories': detailed_categories,
            'count': len(found_skills)
        }
    
    def parse_resume(self, file_path: str) -> Dict[str, any]:
        """Main method to parse resume and extract all information"""
        print(f"📄 Parsing resume: {file_path}")
        
        # Extract text
        raw_text = self.extract_text(file_path)
        
        if not raw_text:
            return {'error': 'Failed to extract text from resume'}
        
        # Extract entities
        entities = self.nlp.extract_entities(raw_text)
        
        # Extract various information
        contact_info = self.extract_contact_info(raw_text)
        education = self.extract_education(raw_text)
        experience_details = self.extract_experience_details(raw_text)
        years_of_exp = self.nlp.extract_years_of_experience(raw_text)
        skills_data = self.extract_skills(raw_text)
        
        # Extract bullet points (achievements)
        bullet_points = self.nlp.extract_bullet_points(raw_text)
        
        # Structure the parsed data
        parsed_data = {
            'raw_text': raw_text,
            'contact_info': contact_info,
            'education': education,
            'experience': {
                'years': years_of_exp,
                'details': experience_details
            },
            'skills': skills_data,
            'entities': entities,
            'achievements': bullet_points[:10],  # Top 10 bullet points
            'summary': raw_text[:500] + '...' if len(raw_text) > 500 else raw_text
        }
        
        print(f"✅ Resume parsed successfully!")
        print(f"   - Skills found: {skills_data['count']}")
        print(f"   - Experience: {years_of_exp} years")
        print(f"   - Education entries: {len(education)}")
        
        return parsed_data

# Global instance
resume_parser = ResumeParser()
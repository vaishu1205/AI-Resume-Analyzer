"""
Job Description Parser Module
Extracts requirements, skills, and qualifications from job descriptions
"""

import re
from typing import Dict, List, Set
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.model.nlp_utils import nlp_processor
from data.skills_database import get_all_skills, SKILL_CATEGORIES

class JDParser:
    """Parse and extract structured data from job descriptions"""
    
    def __init__(self):
        """Initialize JD parser with skill database"""
        self.skills_db = get_all_skills()
        self.nlp = nlp_processor
        
        # Common section headers in job descriptions
        self.section_headers = {
            'responsibilities': ['responsibilities', 'duties', 'role', 'what you will do', 'job description'],
            'requirements': ['requirements', 'qualifications', 'required', 'must have', 'essential'],
            'preferred': ['preferred', 'nice to have', 'desired', 'bonus', 'plus'],
            'benefits': ['benefits', 'perks', 'what we offer', 'compensation'],
            'about': ['about us', 'about the company', 'who we are']
        }
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from job description file"""
        try:
            file_extension = file_path.lower().split('.')[-1]
            
            if file_extension == 'txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            elif file_extension == 'pdf':
                # Use resume parser's PDF extraction
                from backend.model.resume_parser import resume_parser
                return resume_parser.extract_text_from_pdf(file_path)
            elif file_extension in ['docx', 'doc']:
                from backend.model.resume_parser import resume_parser
                return resume_parser.extract_text_from_docx(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            print(f"Error reading file: {e}")
            return ""
    
    def identify_sections(self, text: str) -> Dict[str, str]:
        """Identify and extract different sections from JD"""
        sections = {
            'responsibilities': '',
            'requirements': '',
            'preferred': '',
            'benefits': '',
            'about': '',
            'other': ''
        }
        
        lines = text.split('\n')
        current_section = 'other'
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if line is a section header
            section_found = False
            for section_type, keywords in self.section_headers.items():
                if any(keyword in line_lower for keyword in keywords):
                    current_section = section_type
                    section_found = True
                    break
            
            # Add line to current section
            if not section_found and line.strip():
                sections[current_section] += line + '\n'
        
        return sections
    
    def extract_required_skills(self, text: str) -> Dict[str, any]:
        """Extract required skills from job description"""
        # Clean text
        cleaned_text = self.nlp.clean_text(text)
        
        # Extract skills using pattern matching
        found_skills = self.nlp.extract_skills_pattern(cleaned_text, self.skills_db)
        
        # Categorize skills
        categorized = self.nlp.categorize_skills(found_skills)
        
        # Detailed categorization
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
    
    def extract_experience_required(self, text: str) -> Dict[str, any]:
        """Extract required experience from JD"""
        experience_data = {
            'min_years': 0,
            'max_years': None,
            'level': 'Not specified'
        }
        
        text_lower = text.lower()
        
        # Patterns for experience requirements
        patterns = [
            r'(\d+)\+?\s*(?:to|\-)\s*(\d+)\s*(?:years?|yrs?)',  # 3-5 years
            r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?experience',  # 3+ years
            r'minimum\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)',  # minimum 3 years
            r'at least\s+(\d+)\s*(?:years?|yrs?)',  # at least 3 years
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                if isinstance(matches[0], tuple) and len(matches[0]) == 2:
                    experience_data['min_years'] = int(matches[0][0])
                    experience_data['max_years'] = int(matches[0][1])
                else:
                    experience_data['min_years'] = int(matches[0])
                break
        
        # Determine experience level
        min_years = experience_data['min_years']
        if min_years == 0:
            if any(keyword in text_lower for keyword in ['entry level', 'fresher', 'graduate', 'intern']):
                experience_data['level'] = 'Entry Level'
        elif min_years <= 2:
            experience_data['level'] = 'Entry to Mid Level'
        elif min_years <= 5:
            experience_data['level'] = 'Mid Level'
        elif min_years <= 8:
            experience_data['level'] = 'Senior Level'
        else:
            experience_data['level'] = 'Expert/Lead Level'
        
        return experience_data
    
    def extract_education_requirements(self, text: str) -> List[str]:
        """Extract education requirements"""
        education_requirements = []
        
        degree_patterns = [
            r'(Bachelor\'?s?\s+(?:degree|of|in)\s+[\w\s]+)',
            r'(Master\'?s?\s+(?:degree|of|in)\s+[\w\s]+)',
            r'(Ph\.?D\.?\s+(?:degree|in)\s+[\w\s]+)',
            r'(B\.?S\.?|B\.?A\.?|B\.?Tech|B\.?E\.?)\s+in\s+[\w\s]+',
            r'(M\.?S\.?|M\.?A\.?|M\.?Tech|MBA)\s+in\s+[\w\s]+',
        ]
        
        for pattern in degree_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            education_requirements.extend(matches)
        
        # Remove duplicates and clean
        education_requirements = list(set([req.strip() for req in education_requirements]))
        
        return education_requirements
    
    def extract_job_title(self, text: str) -> str:
        """Extract job title from JD"""
        lines = text.split('\n')
        
        # Usually the job title is in the first few lines
        for line in lines[:5]:
            line = line.strip()
            if line and len(line.split()) <= 6:  # Job titles are usually short
                # Exclude common non-title phrases
                exclude_words = ['company', 'location', 'posted', 'apply', 'description']
                if not any(word in line.lower() for word in exclude_words):
                    return line
        
        return "Job Title Not Found"
    
    def extract_company_info(self, text: str) -> Dict[str, str]:
        """Extract company information"""
        entities = self.nlp.extract_entities(text)
        
        return {
            'organizations': entities.get('organizations', [])[:3],  # Top 3 organizations
            'locations': entities.get('locations', [])[:3]  # Top 3 locations
        }
    
    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """Extract important keywords from JD"""
        # Get noun phrases
        noun_phrases = self.nlp.extract_noun_phrases(text)
        
        # Combine with found skills
        skills_data = self.extract_required_skills(text)
        all_keywords = list(set(noun_phrases + skills_data['all_skills']))
        
        # Return top N
        return all_keywords[:top_n]
    
    def categorize_requirements(self, text: str) -> Dict[str, List[str]]:
        """Categorize requirements into must-have and nice-to-have"""
        sections = self.identify_sections(text)
        
        requirements = {
            'must_have': [],
            'nice_to_have': []
        }
        
        # Extract must-have requirements
        if sections['requirements']:
            must_have_bullets = self.nlp.extract_bullet_points(sections['requirements'])
            requirements['must_have'] = must_have_bullets
        
        # Extract nice-to-have requirements
        if sections['preferred']:
            nice_to_have_bullets = self.nlp.extract_bullet_points(sections['preferred'])
            requirements['nice_to_have'] = nice_to_have_bullets
        
        return requirements
    
    def parse_jd(self, text_or_path: str) -> Dict[str, any]:
        """Main method to parse job description"""
        print(f"💼 Parsing job description...")
        
        # Check if input is a file path or direct text
        if len(text_or_path) < 500 and (text_or_path.endswith('.txt') or 
                                         text_or_path.endswith('.pdf') or 
                                         text_or_path.endswith('.docx')):
            raw_text = self.extract_text_from_file(text_or_path)
        else:
            raw_text = text_or_path
        
        if not raw_text:
            return {'error': 'Failed to extract text from job description'}
        
        # Extract all information
        sections = self.identify_sections(raw_text)
        job_title = self.extract_job_title(raw_text)
        skills_data = self.extract_required_skills(raw_text)
        experience_req = self.extract_experience_required(raw_text)
        education_req = self.extract_education_requirements(raw_text)
        company_info = self.extract_company_info(raw_text)
        keywords = self.extract_keywords(raw_text)
        categorized_req = self.categorize_requirements(raw_text)
        
        # Structure the parsed data
        parsed_data = {
            'raw_text': raw_text,
            'job_title': job_title,
            'company_info': company_info,
            'sections': sections,
            'required_skills': skills_data,
            'experience_required': experience_req,
            'education_required': education_req,
            'keywords': keywords,
            'requirements': categorized_req,
            'summary': sections.get('responsibilities', raw_text[:500])
        }
        
        print(f"✅ Job description parsed successfully!")
        print(f"   - Job Title: {job_title}")
        print(f"   - Required Skills: {skills_data['count']}")
        print(f"   - Experience: {experience_req['level']} ({experience_req['min_years']}+ years)")
        
        return parsed_data

# Global instance
jd_parser = JDParser()
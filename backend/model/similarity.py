"""
Similarity Calculator Module
Calculates match scores between resumes and job descriptions
Uses weighted scoring, cosine similarity, and skill matching
"""

import sys
import os
from typing import Dict, List, Set
from backend.model.ats_analyzer import ats_analyzer

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.model.nlp_utils import nlp_processor

class SimilarityCalculator:
    """Calculate similarity and match scores between resume and JD"""
    
    def __init__(self):
        """Initialize similarity calculator"""
        self.nlp = nlp_processor
        
        # Weights for different matching components
        self.weights = {
            'skills': 0.40,          # 40% weight to skills match
            'experience': 0.20,      # 20% weight to experience match
            'education': 0.15,       # 15% weight to education match
            'semantic': 0.25         # 25% weight to semantic similarity
        }
    
    def calculate_skill_match(self, resume_skills: List[str], jd_skills: List[str]) -> Dict[str, any]:
        """Calculate skill matching score"""
        resume_skills_set = set([s.lower() for s in resume_skills])
        jd_skills_set = set([s.lower() for s in jd_skills])
        
        if not jd_skills_set:
            return {
        'score': 0.0,
        'matched_skills': [],
        'missing_skills': [],
        'match_percentage': 0.0,
        'total_jd_skills': 0,
        'total_resume_skills': len(resume_skills_set),
        'matched_count': 0,
        'missing_count': 0,
        'extra_skills': list(resume_skills_set)
    }
        
        # Find matched and missing skills
        matched_skills = resume_skills_set.intersection(jd_skills_set)
        missing_skills = jd_skills_set - resume_skills_set
        extra_skills = resume_skills_set - jd_skills_set
        
        # Calculate match percentage
        match_percentage = (len(matched_skills) / len(jd_skills_set)) * 100
        
        # Calculate score (0-1)
        score = len(matched_skills) / len(jd_skills_set) if jd_skills_set else 0
        
        return {
            'score': round(score, 2),
            'matched_skills': list(matched_skills),
            'missing_skills': list(missing_skills),
            'extra_skills': list(extra_skills),
            'match_percentage': round(match_percentage, 2),
            'total_jd_skills': len(jd_skills_set),
            'total_resume_skills': len(resume_skills_set),
            'matched_count': len(matched_skills)
        }
    
    def calculate_experience_match(self, resume_years: float, jd_min_years: int) -> Dict[str, any]:
        """Calculate experience matching score"""
        if jd_min_years == 0:
            return {
                'score': 1.0,
                'meets_requirement': True,
                'message': 'No specific experience required'
            }
        
        meets_requirement = resume_years >= jd_min_years
        
        # Calculate score
        if resume_years >= jd_min_years:
            score = 1.0
            message = f"Meets requirement ({resume_years} >= {jd_min_years} years)"
        else:
            # Partial credit for having some experience
            score = resume_years / jd_min_years if jd_min_years > 0 else 0
            gap = jd_min_years - resume_years
            message = f"Short by {gap} years ({resume_years} < {jd_min_years} years)"
        
        return {
            'score': round(score, 2),
            'meets_requirement': meets_requirement,
            'resume_years': resume_years,
            'required_years': jd_min_years,
            'message': message
        }
    
    def calculate_education_match(self, resume_education: List[Dict], jd_education: List[str]) -> Dict[str, any]:
        """Calculate education matching score"""
        if not jd_education:
            return {
                'score': 1.0,
                'meets_requirement': True,
                'message': 'No specific education required'
            }
        
        if not resume_education:
            return {
                'score': 0.0,
                'meets_requirement': False,
                'message': 'No education information found in resume'
            }
        
        # Extract degree levels
        degree_hierarchy = {
            'phd': 4, 'doctorate': 4, 'doctor': 4,
            'master': 3, 'mba': 3, 'ms': 3, 'ma': 3,
            'bachelor': 2, 'bs': 2, 'ba': 2, 'be': 2, 'btech': 2,
            'associate': 1, 'diploma': 1
        }
        
        # Get highest degree from resume
        resume_level = 0
        for edu in resume_education:
            degree = edu.get('degree', '').lower()
            for key, level in degree_hierarchy.items():
                if key in degree:
                    resume_level = max(resume_level, level)
        
        # Get required degree level from JD
        required_level = 0
        for edu_req in jd_education:
            edu_req_lower = edu_req.lower()
            for key, level in degree_hierarchy.items():
                if key in edu_req_lower:
                    required_level = max(required_level, level)
        
        # Calculate score
        meets_requirement = resume_level >= required_level
        
        if resume_level >= required_level:
            score = 1.0
            message = "Meets education requirement"
        else:
            score = resume_level / required_level if required_level > 0 else 0
            message = "Does not fully meet education requirement"
        
        return {
            'score': round(score, 2),
            'meets_requirement': meets_requirement,
            'message': message
        }
    
    def calculate_semantic_similarity(self, resume_text: str, jd_text: str) -> Dict[str, any]:
        """Calculate semantic similarity between resume and JD texts"""
        # Calculate overall similarity
        overall_similarity = self.nlp.calculate_similarity(resume_text, jd_text)
        
        # Calculate section-wise similarities
        resume_sections = resume_text.split('\n\n')[:5]  # Top 5 sections
        jd_sections = jd_text.split('\n\n')[:5]
        
        section_similarities = []
        for r_section in resume_sections:
            if r_section.strip():
                for j_section in jd_sections:
                    if j_section.strip():
                        sim = self.nlp.calculate_similarity(r_section, j_section)
                        section_similarities.append(sim)
        
        avg_section_similarity = sum(section_similarities) / len(section_similarities) if section_similarities else 0
        
        return {
            'score': round(overall_similarity, 2),
            'overall_similarity': round(overall_similarity * 100, 2),
            'section_similarity': round(avg_section_similarity * 100, 2)
        }
    
    def calculate_category_match(self, resume_skills: Dict, jd_skills: Dict) -> Dict[str, Dict]:
        """Calculate match for each skill category"""
        category_matches = {}
        
        resume_categories = resume_skills.get('detailed_categories', {})
        jd_categories = jd_skills.get('detailed_categories', {})
        
        # Get all unique categories
        all_categories = set(list(resume_categories.keys()) + list(jd_categories.keys()))
        
        for category in all_categories:
            resume_cat_skills = set([s.lower() for s in resume_categories.get(category, [])])
            jd_cat_skills = set([s.lower() for s in jd_categories.get(category, [])])
            
            if jd_cat_skills:
                matched = resume_cat_skills.intersection(jd_cat_skills)
                missing = jd_cat_skills - resume_cat_skills
                
                match_percentage = (len(matched) / len(jd_cat_skills)) * 100
                
                category_matches[category] = {
                    'matched': list(matched),
                    'missing': list(missing),
                    'match_percentage': round(match_percentage, 2),
                    'required_count': len(jd_cat_skills),
                    'matched_count': len(matched)
                }
        
        return category_matches
    
    def calculate_overall_match(self, resume_data: Dict, jd_data: Dict) -> Dict[str, any]:
        """Calculate overall match score using weighted components"""
        print("🔄 Calculating match scores...")
        
        # Extract data
        resume_skills = resume_data.get('skills', {}).get('all_skills', [])
        jd_skills = jd_data.get('required_skills', {}).get('all_skills', [])
        
        resume_years = resume_data.get('experience', {}).get('years', 0)
        jd_min_years = jd_data.get('experience_required', {}).get('min_years', 0)
        
        resume_education = resume_data.get('education', [])
        jd_education = jd_data.get('education_required', [])
        
        resume_text = resume_data.get('raw_text', '')
        jd_text = jd_data.get('raw_text', '')
        
        # Calculate individual scores
        skill_match = self.calculate_skill_match(resume_skills, jd_skills)
        experience_match = self.calculate_experience_match(resume_years, jd_min_years)
        education_match = self.calculate_education_match(resume_education, jd_education)
        semantic_match = self.calculate_semantic_similarity(resume_text, jd_text)
        
        # Calculate category-wise match
        category_match = self.calculate_category_match(
            resume_data.get('skills', {}),
            jd_data.get('required_skills', {})
        )
            # Calculate ATS compatibility score
        print("🔄 Analyzing ATS compatibility...")
        ats_analysis = ats_analyzer.analyze_ats_compatibility(
            resume_text,
            resume_skills
        )
        print(f"✅ ATS Score: {ats_analysis['overall_score']}")
        
        
        # Calculate weighted overall score
        overall_score = (
            skill_match['score'] * self.weights['skills'] +
            experience_match['score'] * self.weights['experience'] +
            education_match['score'] * self.weights['education'] +
            semantic_match['score'] * self.weights['semantic']
        )
        
        # Calculate final percentage
        final_percentage = round(overall_score * 100, 2)
        
        # Determine match level
        if final_percentage >= 80:
            match_level = "Excellent Match"
            recommendation = "Highly recommended! Strong alignment with job requirements."
        elif final_percentage >= 60:
            match_level = "Good Match"
            recommendation = "Good fit. Consider addressing missing skills in cover letter."
        elif final_percentage >= 40:
            match_level = "Moderate Match"
            recommendation = "Partial match. Significant skill gaps need attention."
        else:
            match_level = "Low Match"
            recommendation = "Limited alignment. Consider upskilling before applying."
        
        print(f"✅ Match calculation complete!")
        print(f"   - Overall Score: {final_percentage}%")
        print(f"   - Match Level: {match_level}")
        
        # Return comprehensive results
        return {
            'overall_score': round(overall_score, 2),
            'final_percentage': final_percentage,
            'match_level': match_level,
            'recommendation': recommendation,
            'breakdown': {
                'skills': {
                    'score': skill_match['score'],
                    'weight': self.weights['skills'],
                    'contribution': round(skill_match['score'] * self.weights['skills'] * 100, 2),
                    'details': skill_match
                },
                'experience': {
                    'score': experience_match['score'],
                    'weight': self.weights['experience'],
                    'contribution': round(experience_match['score'] * self.weights['experience'] * 100, 2),
                    'details': experience_match
                },
                'education': {
                    'score': education_match['score'],
                    'weight': self.weights['education'],
                    'contribution': round(education_match['score'] * self.weights['education'] * 100, 2),
                    'details': education_match
                },
                'semantic': {
                    'score': semantic_match['score'],
                    'weight': self.weights['semantic'],
                    'contribution': round(semantic_match['score'] * self.weights['semantic'] * 100, 2),
                    'details': semantic_match
                }
            },
            'category_match': category_match,
            'ats_analysis': ats_analysis,
            'summary': {
                'matched_skills_count': len(skill_match['matched_skills']),
                'missing_skills_count': len(skill_match['missing_skills']),
                'total_required_skills': skill_match['total_jd_skills'],
                'experience_gap': max(0, jd_min_years - resume_years) if jd_min_years else 0,
                'ats_score': ats_analysis['overall_score']
            }
        }

# Global instance
similarity_calculator = SimilarityCalculator()
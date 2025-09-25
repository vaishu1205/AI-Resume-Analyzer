"""
ATS (Applicant Tracking System) Analyzer
Analyzes resume compatibility with ATS systems
"""

import re
from typing import Dict, List

class ATSAnalyzer:
    """Analyze resume for ATS compatibility"""
    
    def __init__(self):
        # ATS-friendly keywords
        self.ats_keywords = {
            'action_verbs': [
                'achieved', 'administered', 'analyzed', 'built', 'collaborated',
                'created', 'developed', 'executed', 'implemented', 'improved',
                'led', 'managed', 'optimized', 'organized', 'reduced', 'solved'
            ],
            'technical_terms': [
                'software', 'programming', 'development', 'database', 'system',
                'application', 'technology', 'platform', 'framework', 'tool'
            ]
        }
        
        # ATS problematic elements
        self.ats_issues = {
            'images': r'\.(jpg|jpeg|png|gif|bmp)',
            'tables': r'<table|<tr|<td',
            'graphics': r'<svg|<img',
            'special_chars': r'[★☆●○■□▪▫]',
            'fancy_fonts': r'font-family:\s*[\'"][^"\']*script',
        }
    
    def analyze_ats_compatibility(self, resume_text: str, resume_skills: List[str]) -> Dict:
        """Comprehensive ATS compatibility analysis"""
        
        # Initialize scores
        scores = {
            'format_score': 0,
            'keyword_score': 0,
            'structure_score': 0,
            'readability_score': 0
        }
        
        issues = []
        recommendations = []
        
        # 1. Format Analysis (25 points)
        format_analysis = self._analyze_format(resume_text)
        scores['format_score'] = format_analysis['score']
        issues.extend(format_analysis['issues'])
        recommendations.extend(format_analysis['recommendations'])
        
        # 2. Keyword Density Analysis (30 points)
        keyword_analysis = self._analyze_keywords(resume_text, resume_skills)
        scores['keyword_score'] = keyword_analysis['score']
        issues.extend(keyword_analysis['issues'])
        recommendations.extend(keyword_analysis['recommendations'])
        
        # 3. Structure Analysis (25 points)
        structure_analysis = self._analyze_structure(resume_text)
        scores['structure_score'] = structure_analysis['score']
        issues.extend(structure_analysis['issues'])
        recommendations.extend(structure_analysis['recommendations'])
        
        # 4. Readability Analysis (20 points)
        readability_analysis = self._analyze_readability(resume_text)
        scores['readability_score'] = readability_analysis['score']
        issues.extend(readability_analysis['issues'])
        recommendations.extend(readability_analysis['recommendations'])
        
        # Calculate overall ATS score
        total_score = sum(scores.values())
        
        # Determine ATS level
        if total_score >= 85:
            ats_level = "Excellent ATS Compatibility"
            level_color = "#10b981"
        elif total_score >= 70:
            ats_level = "Good ATS Compatibility"
            level_color = "#f59e0b"
        elif total_score >= 50:
            ats_level = "Moderate ATS Compatibility"
            level_color = "#ef4444"
        else:
            ats_level = "Poor ATS Compatibility"
            level_color = "#dc2626"
        
        return {
            'overall_score': round(total_score, 1),
            'ats_level': ats_level,
            'level_color': level_color,
            'detailed_scores': scores,
            'issues': issues[:5],  # Top 5 issues
            'recommendations': recommendations[:8],  # Top 8 recommendations
            'summary': {
                'total_issues': len(issues),
                'critical_issues': len([i for i in issues if i.get('severity') == 'high']),
                'recommendations_count': len(recommendations)
            }
        }
    
    def _analyze_format(self, text: str) -> Dict:
        """Analyze resume format for ATS compatibility"""
        score = 25
        issues = []
        recommendations = []
        
        # Check for problematic elements
        if re.search(self.ats_issues['images'], text.lower()):
            score -= 10
            issues.append({
                'type': 'Format',
                'issue': 'Images detected',
                'severity': 'high'
            })
            recommendations.append("Remove images and graphics - use text descriptions instead")
        
        if re.search(self.ats_issues['special_chars'], text):
            score -= 5
            issues.append({
                'type': 'Format',
                'issue': 'Special characters/symbols used',
                'severity': 'medium'
            })
            recommendations.append("Replace special characters with standard text")
        
        # Check file format (assume good if we can read it)
        if len(text.strip()) == 0:
            score -= 15
            issues.append({
                'type': 'Format',
                'issue': 'Unable to extract text properly',
                'severity': 'high'
            })
        
        return {
            'score': max(0, score),
            'issues': issues,
            'recommendations': recommendations
        }
    
    def _analyze_keywords(self, text: str, skills: List[str]) -> Dict:
        """Analyze keyword usage and density"""
        score = 30
        issues = []
        recommendations = []
        
        text_lower = text.lower()
        
        # Count action verbs
        action_verb_count = sum(1 for verb in self.ats_keywords['action_verbs'] 
                              if verb in text_lower)
        
        if action_verb_count < 5:
            score -= 10
            issues.append({
                'type': 'Keywords',
                'issue': f'Only {action_verb_count} action verbs found',
                'severity': 'high'
            })
            recommendations.append("Use more action verbs (achieved, developed, managed, etc.)")
        
        # Check technical terms
        tech_term_count = sum(1 for term in self.ats_keywords['technical_terms'] 
                             if term in text_lower)
        
        if tech_term_count < 3:
            score -= 8
            issues.append({
                'type': 'Keywords',
                'issue': 'Limited technical terminology',
                'severity': 'medium'
            })
            recommendations.append("Include more industry-specific technical terms")
        
        # Check skill repetition (good for ATS)
        skill_mentions = {}
        for skill in skills:
            count = text_lower.count(skill.lower())
            skill_mentions[skill] = count
        
        repeated_skills = [skill for skill, count in skill_mentions.items() if count > 1]
        if len(repeated_skills) < len(skills) * 0.3:  # Less than 30% skills repeated
            score -= 7
            recommendations.append("Repeat important skills throughout your resume")
        
        return {
            'score': max(0, score),
            'issues': issues,
            'recommendations': recommendations
        }
    
    def _analyze_structure(self, text: str) -> Dict:
        """Analyze resume structure"""
        score = 25
        issues = []
        recommendations = []
        
        # Check for standard sections
        sections = {
            'experience': ['experience', 'work history', 'employment', 'professional experience'],
            'education': ['education', 'academic', 'degree', 'university', 'college'],
            'skills': ['skills', 'technical skills', 'competencies', 'expertise'],
            'contact': ['email', 'phone', 'contact', '@']
        }
        
        text_lower = text.lower()
        missing_sections = []
        
        for section_name, keywords in sections.items():
            if not any(keyword in text_lower for keyword in keywords):
                missing_sections.append(section_name)
        
        if missing_sections:
            score -= len(missing_sections) * 5
            issues.append({
                'type': 'Structure',
                'issue': f'Missing sections: {", ".join(missing_sections)}',
                'severity': 'high'
            })
            recommendations.append(f"Add missing sections: {', '.join(missing_sections)}")
        
        # Check for bullet points
        bullet_count = len(re.findall(r'^\s*[-•*]', text, re.MULTILINE))
        if bullet_count < 5:
            score -= 8
            issues.append({
                'type': 'Structure',
                'issue': 'Limited use of bullet points',
                'severity': 'medium'
            })
            recommendations.append("Use bullet points to list achievements and responsibilities")
        
        return {
            'score': max(0, score),
            'issues': issues,
            'recommendations': recommendations
        }
    
    def _analyze_readability(self, text: str) -> Dict:
        """Analyze text readability for ATS"""
        score = 20
        issues = []
        recommendations = []
        
        # Check text length
        word_count = len(text.split())
        
        if word_count < 200:
            score -= 10
            issues.append({
                'type': 'Content',
                'issue': 'Resume too short',
                'severity': 'high'
            })
            recommendations.append("Expand your resume with more detailed descriptions")
        elif word_count > 800:
            score -= 5
            issues.append({
                'type': 'Content',
                'issue': 'Resume too long',
                'severity': 'medium'
            })
            recommendations.append("Consider condensing content to 1-2 pages")
        
        # Check for overly complex sentences
        sentences = re.split(r'[.!?]+', text)
        long_sentences = [s for s in sentences if len(s.split()) > 25]
        
        if len(long_sentences) > len(sentences) * 0.3:
            score -= 5
            recommendations.append("Break down long sentences for better readability")
        
        return {
            'score': max(0, score),
            'issues': issues,
            'recommendations': recommendations
        }

# Global instance
ats_analyzer = ATSAnalyzer()
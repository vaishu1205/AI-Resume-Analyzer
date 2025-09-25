"""
Career Suggestions Module
Provides personalized career advice, course recommendations, and skill improvement tips
"""

from typing import Dict, List
import random

class CareerSuggestionsEngine:
    """Generate career suggestions and learning recommendations"""
    
    def __init__(self):
        """Initialize career suggestions engine with course and role databases"""
        
        # Course recommendations mapped to skills
        self.course_database = {
            # Programming Languages
            'Python': [
                {'name': 'Python for Everybody', 'platform': 'Coursera', 'duration': '8 weeks', 'level': 'Beginner'},
                {'name': 'Complete Python Bootcamp', 'platform': 'Udemy', 'duration': '22 hours', 'level': 'All Levels'},
                {'name': 'Python Programming Masterclass', 'platform': 'Udemy', 'duration': '60 hours', 'level': 'Beginner to Advanced'}
            ],
            'Java': [
                {'name': 'Java Programming and Software Engineering', 'platform': 'Coursera', 'duration': '5 months', 'level': 'Beginner'},
                {'name': 'Java Masterclass', 'platform': 'Udemy', 'duration': '80 hours', 'level': 'All Levels'}
            ],
            'JavaScript': [
                {'name': 'The Complete JavaScript Course', 'platform': 'Udemy', 'duration': '69 hours', 'level': 'All Levels'},
                {'name': 'JavaScript Algorithms and Data Structures', 'platform': 'freeCodeCamp', 'duration': '300 hours', 'level': 'Intermediate'}
            ],
            
            # Web Technologies
            'React': [
                {'name': 'React - The Complete Guide', 'platform': 'Udemy', 'duration': '48 hours', 'level': 'All Levels'},
                {'name': 'Advanced React', 'platform': 'Frontend Masters', 'duration': '6 hours', 'level': 'Advanced'}
            ],
            'Node.js': [
                {'name': 'Node.js - The Complete Guide', 'platform': 'Udemy', 'duration': '40 hours', 'level': 'All Levels'},
                {'name': 'Node.js, Express, MongoDB', 'platform': 'Coursera', 'duration': '4 weeks', 'level': 'Intermediate'}
            ],
            'Angular': [
                {'name': 'Angular - The Complete Guide', 'platform': 'Udemy', 'duration': '34 hours', 'level': 'All Levels'}
            ],
            
            # Data Science & AI
            'Machine Learning': [
                {'name': 'Machine Learning Specialization', 'platform': 'Coursera', 'duration': '3 months', 'level': 'Intermediate'},
                {'name': 'Machine Learning A-Z', 'platform': 'Udemy', 'duration': '44 hours', 'level': 'All Levels'},
                {'name': 'Applied Machine Learning', 'platform': 'Coursera', 'duration': '5 weeks', 'level': 'Advanced'}
            ],
            'Data Science': [
                {'name': 'IBM Data Science Professional Certificate', 'platform': 'Coursera', 'duration': '11 months', 'level': 'Beginner'},
                {'name': 'Data Science Bootcamp', 'platform': 'Udemy', 'duration': '25 hours', 'level': 'All Levels'}
            ],
            'Deep Learning': [
                {'name': 'Deep Learning Specialization', 'platform': 'Coursera', 'duration': '5 months', 'level': 'Intermediate'},
                {'name': 'PyTorch for Deep Learning', 'platform': 'Udemy', 'duration': '26 hours', 'level': 'Intermediate'}
            ],
            
            # Cloud & DevOps
            'AWS': [
                {'name': 'AWS Certified Solutions Architect', 'platform': 'Udemy', 'duration': '27 hours', 'level': 'All Levels'},
                {'name': 'AWS Fundamentals', 'platform': 'Coursera', 'duration': '4 weeks', 'level': 'Beginner'}
            ],
            'Docker': [
                {'name': 'Docker Mastery', 'platform': 'Udemy', 'duration': '19 hours', 'level': 'All Levels'},
                {'name': 'Docker and Kubernetes', 'platform': 'Udemy', 'duration': '22 hours', 'level': 'Intermediate'}
            ],
            'Kubernetes': [
                {'name': 'Kubernetes for Beginners', 'platform': 'Udemy', 'duration': '6 hours', 'level': 'Beginner'},
                {'name': 'Certified Kubernetes Administrator', 'platform': 'Udemy', 'duration': '13 hours', 'level': 'Advanced'}
            ],
            
            # Databases
            'MongoDB': [
                {'name': 'MongoDB - The Complete Guide', 'platform': 'Udemy', 'duration': '17 hours', 'level': 'All Levels'}
            ],
            'SQL': [
                {'name': 'The Complete SQL Bootcamp', 'platform': 'Udemy', 'duration': '9 hours', 'level': 'Beginner'},
                {'name': 'Advanced SQL', 'platform': 'Coursera', 'duration': '4 weeks', 'level': 'Advanced'}
            ],
            
            # Soft Skills
            'Communication': [
                {'name': 'Effective Communication Skills', 'platform': 'Coursera', 'duration': '4 weeks', 'level': 'All Levels'},
                {'name': 'Business Communication', 'platform': 'Udemy', 'duration': '3 hours', 'level': 'All Levels'}
            ],
            'Leadership': [
                {'name': 'Leadership and Management Certificate', 'platform': 'Coursera', 'duration': '6 months', 'level': 'Intermediate'},
                {'name': 'Leadership Skills Training', 'platform': 'Udemy', 'duration': '5 hours', 'level': 'All Levels'}
            ],
            'Project Management': [
                {'name': 'Google Project Management Certificate', 'platform': 'Coursera', 'duration': '6 months', 'level': 'Beginner'},
                {'name': 'PMP Exam Prep', 'platform': 'Udemy', 'duration': '35 hours', 'level': 'Advanced'}
            ]
        }
        
        # Job roles and their required skills
        self.job_roles_database = {
            'Full Stack Developer': {
                'skills': ['JavaScript', 'React', 'Node.js', 'MongoDB', 'HTML', 'CSS', 'Git', 'REST API'],
                'avg_salary': '$75,000 - $120,000',
                'demand': 'Very High'
            },
            'Data Scientist': {
                'skills': ['Python', 'Machine Learning', 'Data Science', 'SQL', 'Pandas', 'NumPy', 'Statistical Analysis'],
                'avg_salary': '$85,000 - $140,000',
                'demand': 'Very High'
            },
            'DevOps Engineer': {
                'skills': ['Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Linux', 'Git', 'Jenkins', 'Terraform'],
                'avg_salary': '$90,000 - $145,000',
                'demand': 'High'
            },
            'Frontend Developer': {
                'skills': ['JavaScript', 'React', 'HTML', 'CSS', 'TypeScript', 'Git', 'Responsive Design'],
                'avg_salary': '$65,000 - $110,000',
                'demand': 'Very High'
            },
            'Backend Developer': {
                'skills': ['Node.js', 'Python', 'Java', 'SQL', 'MongoDB', 'REST API', 'Microservices'],
                'avg_salary': '$70,000 - $125,000',
                'demand': 'Very High'
            },
            'Machine Learning Engineer': {
                'skills': ['Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'NLP', 'Computer Vision'],
                'avg_salary': '$95,000 - $160,000',
                'demand': 'Very High'
            },
            'Cloud Architect': {
                'skills': ['AWS', 'Azure', 'GCP', 'Microservices', 'Docker', 'Kubernetes', 'System Design'],
                'avg_salary': '$110,000 - $180,000',
                'demand': 'High'
            },
            'Mobile Developer': {
                'skills': ['React Native', 'Flutter', 'iOS Development', 'Android Development', 'Mobile UI/UX'],
                'avg_salary': '$70,000 - $130,000',
                'demand': 'High'
            },
            'UI/UX Designer': {
                'skills': ['Figma', 'Adobe XD', 'User Research', 'Prototyping', 'Design Thinking', 'HTML', 'CSS'],
                'avg_salary': '$60,000 - $110,000',
                'demand': 'High'
            },
            'Product Manager': {
                'skills': ['Product Management', 'Agile', 'Scrum', 'Market Research', 'Leadership', 'Communication', 'Strategic Thinking'],
                'avg_salary': '$90,000 - $150,000',
                'demand': 'High'
            }
        }
    
    def get_course_recommendations(self, missing_skills: List[str], top_n: int = 5) -> List[Dict]:
        """Get course recommendations for missing skills"""
        recommendations = []
        
        for skill in missing_skills[:top_n]:  # Limit to top N skills
            # Check if we have courses for this skill
            courses = self.course_database.get(skill, [])
            
            if courses:
                # Pick best course (usually first one)
                course = courses[0]
                recommendations.append({
                    'skill': skill,
                    'course_name': course['name'],
                    'platform': course['platform'],
                    'duration': course['duration'],
                    'level': course['level'],
                    'priority': 'High' if skill in missing_skills[:3] else 'Medium'
                })
            else:
                # Generic recommendation
                recommendations.append({
                    'skill': skill,
                    'course_name': f'Learn {skill}',
                    'platform': 'Udemy/Coursera',
                    'duration': 'Varies',
                    'level': 'All Levels',
                    'priority': 'High' if skill in missing_skills[:3] else 'Medium'
                })
        
        return recommendations
    
    def suggest_alternative_roles(self, user_skills: List[str], top_n: int = 5) -> List[Dict]:
        """Suggest alternative job roles based on current skills"""
        role_matches = []
        
        user_skills_lower = set([s.lower() for s in user_skills])
        
        for role, data in self.job_roles_database.items():
            required_skills = set([s.lower() for s in data['skills']])
            
            # Calculate skill match percentage
            matched_skills = user_skills_lower.intersection(required_skills)
            missing_skills = required_skills - user_skills_lower
            
            match_percentage = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
            
            role_matches.append({
                'role': role,
                'match_percentage': round(match_percentage, 2),
                'matched_skills': list(matched_skills),
                'missing_skills': list(missing_skills),
                'avg_salary': data['avg_salary'],
                'demand': data['demand'],
                'skills_needed': len(missing_skills)
            })
        
        # Sort by match percentage
        role_matches.sort(key=lambda x: x['match_percentage'], reverse=True)
        
        return role_matches[:top_n]
    
    def generate_resume_improvement_tips(self, match_data: Dict) -> List[str]:
        """Generate actionable tips to improve resume"""
        tips = []
        
        # Get match details
        skill_details = match_data['breakdown']['skills']['details']
        experience_details = match_data['breakdown']['experience']['details']
        missing_skills = skill_details.get('missing_skills', [])
        
        # Tip 1: Missing skills
        if len(missing_skills) > 0:
            top_missing = missing_skills[:3]
            tips.append(f"🎯 Add these high-priority skills: {', '.join(top_missing)}")
        
        # Tip 2: Experience
        if not experience_details['meets_requirement']:
            gap = experience_details.get('required_years', 0) - experience_details.get('resume_years', 0)
            tips.append(f"💼 Highlight relevant experience. You need {gap} more years of experience.")
        
        # Tip 3: Keywords optimization
        if match_data['breakdown']['semantic']['score'] < 0.6:
            tips.append("📝 Use more keywords from the job description in your resume")
        
        # Tip 4: Achievements
        if skill_details['match_percentage'] < 70:
            tips.append("🏆 Add quantifiable achievements that demonstrate your skills")
        
        # Tip 5: Format
        tips.append("✨ Use action verbs (Led, Developed, Implemented, Achieved)")
        
        # Tip 6: Tailoring
        tips.append("🎨 Tailor your resume summary to match the job description")
        
        # Tip 7: ATS optimization
        if skill_details['matched_count'] < skill_details['total_jd_skills'] * 0.7:
            tips.append("🤖 Optimize for ATS by including exact keyword matches")
        
        return tips[:6]  # Return top 6 tips
    
    def generate_career_path(self, current_role: str, target_role: str, user_skills: List[str]) -> Dict:
        """Generate career progression path"""
        
        # Get target role requirements
        target_role_data = self.job_roles_database.get(target_role, {})
        required_skills = target_role_data.get('skills', [])
        
        user_skills_lower = set([s.lower() for s in user_skills])
        required_skills_lower = set([s.lower() for s in required_skills])
        
        missing_skills = list(required_skills_lower - user_skills_lower)
        
        # Create timeline
        timeline = []
        
        if len(missing_skills) == 0:
            timeline.append({
                'phase': 'Ready to Apply',
                'duration': 'Now',
                'action': f'You have all required skills for {target_role}. Start applying!'
            })
        elif len(missing_skills) <= 3:
            timeline.append({
                'phase': 'Short-term (1-3 months)',
                'duration': '1-3 months',
                'action': f'Learn: {", ".join(missing_skills[:3])}'
            })
            timeline.append({
                'phase': 'Apply',
                'duration': '3-4 months',
                'action': f'Start applying for {target_role} positions'
            })
        else:
            timeline.append({
                'phase': 'Phase 1 (1-3 months)',
                'duration': '1-3 months',
                'action': f'Learn core skills: {", ".join(missing_skills[:3])}'
            })
            timeline.append({
                'phase': 'Phase 2 (4-6 months)',
                'duration': '4-6 months',
                'action': f'Learn advanced skills: {", ".join(missing_skills[3:6])}'
            })
            timeline.append({
                'phase': 'Apply',
                'duration': '6+ months',
                'action': f'Apply for {target_role} positions'
            })
        
        return {
            'current_role': current_role,
            'target_role': target_role,
            'missing_skills': missing_skills,
            'timeline': timeline,
            'estimated_duration': f"{len(missing_skills) * 1.5:.0f} months"
        }
    
    def generate_comprehensive_suggestions(self, resume_data: Dict, jd_data: Dict, match_data: Dict) -> Dict:
        """Generate comprehensive career suggestions"""
        print("💡 Generating career suggestions...")
        
        # Extract data
        user_skills = resume_data.get('skills', {}).get('all_skills', [])
        missing_skills = match_data['breakdown']['skills']['details'].get('missing_skills', [])
        job_title = jd_data.get('job_title', 'Target Role')
        
        # Generate recommendations
        course_recommendations = self.get_course_recommendations(missing_skills, top_n=5)
        alternative_roles = self.suggest_alternative_roles(user_skills, top_n=5)
        resume_tips = self.generate_resume_improvement_tips(match_data)
        
        # Find closest matching alternative role
        best_alternative = alternative_roles[0] if alternative_roles else None
        
        print(f"✅ Career suggestions generated!")
        print(f"   - Course recommendations: {len(course_recommendations)}")
        print(f"   - Alternative roles: {len(alternative_roles)}")
        print(f"   - Resume tips: {len(resume_tips)}")
        
        return {
            'courses': course_recommendations,
            'alternative_roles': alternative_roles,
            'resume_tips': resume_tips,
            'skill_priority': {
                'critical': missing_skills[:3] if len(missing_skills) >= 3 else missing_skills,
                'important': missing_skills[3:6] if len(missing_skills) > 3 else [],
                'nice_to_have': missing_skills[6:] if len(missing_skills) > 6 else []
            },
            'action_plan': {
                'immediate': 'Apply for jobs that match 60%+ of your skills',
                'short_term': f'Complete 2-3 courses in: {", ".join(missing_skills[:3])}',
                'medium_term': 'Build projects demonstrating new skills',
                'long_term': 'Aim for senior positions or specialized roles'
            },
            'next_steps': [
                '1. Complete top 3 recommended courses',
                '2. Update resume with new keywords',
                '3. Build portfolio projects',
                '4. Network with professionals in the field',
                '5. Apply to matching positions'
            ]
        }

# Global instance
career_suggestions_engine = CareerSuggestionsEngine()
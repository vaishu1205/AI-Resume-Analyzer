"""
NLP Utilities Module - Core ML/NLP Engine
Provides text processing, embeddings, similarity calculations, and skill extraction
"""

import re
import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Set, Tuple
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

class NLPProcessor:
    """Core NLP processing class for resume analysis"""
    
    def __init__(self):
        """Initialize NLP models"""
        try:
            # Load spaCy model
            self.nlp = spacy.load("en_core_web_sm")
        except:
            print("⚠️ spaCy model not found. Downloading...")
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
        
        # Load sentence transformer for embeddings
        print("🔄 Loading AI models...")
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Models loaded successfully!")
        
        # Common stop words for skill extraction
        self.stop_words = set(['experience', 'work', 'working', 'worked', 'using', 'used'])
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep alphanumeric and common punctuation
        text = re.sub(r'[^\w\s\.\,\-\+\#]', ' ', text)
        
        # Remove multiple spaces
        text = ' '.join(text.split())
        
        return text.strip()
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities using spaCy (companies, locations, etc.)"""
        doc = self.nlp(text)
        
        entities = {
            'organizations': [],
            'locations': [],
            'dates': [],
            'persons': []
        }
        
        for ent in doc.ents:
            if ent.label_ == 'ORG':
                entities['organizations'].append(ent.text)
            elif ent.label_ == 'GPE' or ent.label_ == 'LOC':
                entities['locations'].append(ent.text)
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text)
            elif ent.label_ == 'PERSON':
                entities['persons'].append(ent.text)
        
        return entities
    
    def extract_skills_pattern(self, text: str, skill_database: Set[str]) -> Set[str]:
        """Extract skills using pattern matching against skill database"""
        text_lower = text.lower()
        found_skills = set()
        
        for skill in skill_database:
            skill_lower = skill.lower()
            # Use word boundary for exact match
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)
        
        return found_skills
    
    def extract_noun_phrases(self, text: str) -> List[str]:
        """Extract noun phrases as potential skills"""
        doc = self.nlp(text)
        noun_phrases = []
        
        for chunk in doc.noun_chunks:
            # Filter out very short or very long phrases
            if 2 <= len(chunk.text.split()) <= 4:
                phrase = chunk.text.lower().strip()
                if phrase not in self.stop_words:
                    noun_phrases.append(phrase)
        
        return noun_phrases
    
    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for list of texts using Sentence Transformers"""
        if not texts:
            return np.array([])
        
        embeddings = self.embedder.encode(texts)
        return embeddings
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        if not text1 or not text2:
            return 0.0
        
        embeddings = self.get_embeddings([text1, text2])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        
        return float(similarity)
    
    def calculate_batch_similarity(self, text: str, text_list: List[str]) -> List[float]:
        """Calculate similarity between one text and a list of texts"""
        if not text or not text_list:
            return []
        
        text_embedding = self.get_embeddings([text])
        list_embeddings = self.get_embeddings(text_list)
        
        similarities = cosine_similarity(text_embedding, list_embeddings)[0]
        
        return similarities.tolist()
    
    def extract_years_of_experience(self, text: str) -> float:
        """Extract years of experience from text"""
        # Patterns for experience
        patterns = [
            r'(\d+)\s*(?:\+)?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience\s+(?:of\s+)?(\d+)\s*(?:\+)?\s*(?:years?|yrs?)',
            r'(\d+)\s*(?:\+)?\s*(?:years?|yrs?)',
        ]
        
        text_lower = text.lower()
        years = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            years.extend([float(m) for m in matches])
        
        return max(years) if years else 0.0
    
    def rank_sentences(self, sentences: List[str], query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Rank sentences by relevance to query"""
        if not sentences or not query:
            return []
        
        similarities = self.calculate_batch_similarity(query, sentences)
        
        # Combine sentences with scores and sort
        ranked = [(sent, score) for sent, score in zip(sentences, similarities)]
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        return ranked[:top_k]
    
    def extract_bullet_points(self, text: str) -> List[str]:
        """Extract bullet points from text"""
        lines = text.split('\n')
        bullets = []
        
        bullet_patterns = [r'^\s*[-•*]\s+', r'^\s*\d+\.\s+']
        
        for line in lines:
            line = line.strip()
            if line:
                for pattern in bullet_patterns:
                    if re.match(pattern, line):
                        clean_line = re.sub(pattern, '', line).strip()
                        if clean_line:
                            bullets.append(clean_line)
                        break
        
        return bullets
    
    def categorize_skills(self, skills: Set[str]) -> Dict[str, List[str]]:
        """Categorize skills into technical, soft skills, tools, etc."""
        # Technical keywords
        technical_indicators = {
            'python', 'java', 'javascript', 'c++', 'sql', 'html', 'css',
            'machine learning', 'data science', 'algorithm', 'database',
            'api', 'framework', 'library', 'programming', 'development',
            'software', 'web', 'mobile', 'cloud', 'devops', 'ai', 'ml'
        }
        
        # Soft skill keywords
        soft_indicators = {
            'communication', 'leadership', 'teamwork', 'problem solving',
            'analytical', 'critical thinking', 'management', 'collaboration',
            'presentation', 'interpersonal', 'organizational', 'time management'
        }
        
        # Tool/technology indicators
        tool_indicators = {
            'aws', 'azure', 'docker', 'kubernetes', 'git', 'jira', 'jenkins',
            'tensorflow', 'pytorch', 'react', 'angular', 'vue', 'node',
            'excel', 'powerpoint', 'tableau', 'power bi'
        }
        
        categorized = {
            'technical': [],
            'soft_skills': [],
            'tools': [],
            'other': []
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            
            # Check technical skills
            if any(tech in skill_lower for tech in technical_indicators):
                categorized['technical'].append(skill)
            # Check soft skills
            elif any(soft in skill_lower for soft in soft_indicators):
                categorized['soft_skills'].append(skill)
            # Check tools
            elif any(tool in skill_lower for tool in tool_indicators):
                categorized['tools'].append(skill)
            else:
                categorized['other'].append(skill)
        
        return categorized
    
    def extract_email(self, text: str) -> str:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else ""
    
    def extract_phone(self, text: str) -> str:
        """Extract phone number from text"""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\d{10}',
            r'\d{3}[-.\s]\d{3}[-.\s]\d{4}'
        ]
        
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                return phones[0]
        return ""

# Global instance
nlp_processor = NLPProcessor()
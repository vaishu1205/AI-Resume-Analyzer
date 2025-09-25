"""
Text Cleaning Utility
Advanced text preprocessing and cleaning functions
"""

import re
from typing import List, Set

class TextCleaner:
    """Advanced text cleaning and preprocessing"""
    
    def __init__(self):
        """Initialize text cleaner with common patterns"""
        
        # Common email patterns
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        # Phone patterns
        self.phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\d{10}',
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}'
        ]
        
        # URL pattern
        self.url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        
        # Common stop words for resume parsing
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that',
            'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }
    
    def remove_extra_whitespace(self, text: str) -> str:
        """Remove extra whitespace"""
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        return text
    
    def remove_special_characters(self, text: str, keep_alphanumeric: bool = True) -> str:
        """Remove special characters"""
        if keep_alphanumeric:
            # Keep letters, numbers, and basic punctuation
            text = re.sub(r'[^a-zA-Z0-9\s\.\,\-\+\#\(\)]', ' ', text)
        else:
            # Remove all special characters
            text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        
        return self.remove_extra_whitespace(text)
    
    def remove_emails(self, text: str) -> str:
        """Remove email addresses"""
        return re.sub(self.email_pattern, '', text)
    
    def remove_phone_numbers(self, text: str) -> str:
        """Remove phone numbers"""
        for pattern in self.phone_patterns:
            text = re.sub(pattern, '', text)
        return text
    
    def remove_urls(self, text: str) -> str:
        """Remove URLs"""
        return re.sub(self.url_pattern, '', text)
    
    def remove_personal_info(self, text: str) -> str:
        """Remove personal information (emails, phones, URLs)"""
        text = self.remove_emails(text)
        text = self.remove_phone_numbers(text)
        text = self.remove_urls(text)
        return self.remove_extra_whitespace(text)
    
    def normalize_text(self, text: str) -> str:
        """Normalize text (lowercase, remove extra spaces)"""
        text = text.lower()
        text = self.remove_extra_whitespace(text)
        return text
    
    def remove_stop_words(self, text: str) -> str:
        """Remove common stop words"""
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in self.stop_words]
        return ' '.join(filtered_words)
    
    def clean_for_analysis(self, text: str, remove_personal: bool = True) -> str:
        """
        Comprehensive cleaning for text analysis
        
        Args:
            text: Input text
            remove_personal: Whether to remove personal information
        
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove personal info if requested
        if remove_personal:
            text = self.remove_personal_info(text)
        
        # Remove special characters
        text = self.remove_special_characters(text, keep_alphanumeric=True)
        
        # Remove extra whitespace
        text = self.remove_extra_whitespace(text)
        
        return text
    
    def extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text"""
        # Split on periods, exclamation marks, and question marks
        sentences = re.split(r'[.!?]+', text)
        
        # Clean and filter sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def extract_lines(self, text: str, min_length: int = 3) -> List[str]:
        """Extract non-empty lines from text"""
        lines = text.split('\n')
        lines = [line.strip() for line in lines if len(line.strip()) > min_length]
        return lines
    
    def remove_duplicate_lines(self, text: str) -> str:
        """Remove duplicate lines while preserving order"""
        lines = self.extract_lines(text)
        seen = set()
        unique_lines = []
        
        for line in lines:
            line_lower = line.lower()
            if line_lower not in seen:
                seen.add(line_lower)
                unique_lines.append(line)
        
        return '\n'.join(unique_lines)
    
    def clean_bullet_points(self, text: str) -> List[str]:
        """Clean and extract bullet points"""
        lines = self.extract_lines(text)
        bullet_points = []
        
        bullet_patterns = [r'^\s*[-•*]\s+', r'^\s*\d+\.\s+', r'^\s*[a-zA-Z]\.\s+']
        
        for line in lines:
            for pattern in bullet_patterns:
                if re.match(pattern, line):
                    # Remove bullet marker
                    clean_line = re.sub(pattern, '', line).strip()
                    if clean_line:
                        bullet_points.append(clean_line)
                    break
        
        return bullet_points
    
    def standardize_spacing(self, text: str) -> str:
        """Standardize spacing around punctuation"""
        # Add space after periods, commas if missing
        text = re.sub(r'([.,!?])([A-Za-z])', r'\1 \2', text)
        
        # Remove space before punctuation
        text = re.sub(r'\s+([.,!?])', r'\1', text)
        
        # Standardize spacing
        text = self.remove_extra_whitespace(text)
        
        return text
    
    def remove_numbers(self, text: str) -> str:
        """Remove standalone numbers"""
        text = re.sub(r'\b\d+\b', '', text)
        return self.remove_extra_whitespace(text)
    
    def clean_for_skill_extraction(self, text: str) -> str:
        """Clean text specifically for skill extraction"""
        # Keep technical terms and special characters like +, #
        text = re.sub(r'[^a-zA-Z0-9\s\.\+\#\-]', ' ', text)
        text = self.remove_extra_whitespace(text)
        return text
    
    def split_camel_case(self, text: str) -> str:
        """Split camelCase and PascalCase words"""
        # Insert space before uppercase letters that follow lowercase
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        return text
    
    def preprocess_for_matching(self, text: str) -> str:
        """Preprocess text for similarity matching"""
        # Keep most content intact but clean formatting
        text = self.standardize_spacing(text)
        text = self.remove_duplicate_lines(text)
        text = self.remove_extra_whitespace(text)
        return text

# Global instance
text_cleaner = TextCleaner()
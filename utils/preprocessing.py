"""Text preprocessing utilities"""

import re
import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)

class TextPreprocessor:
    """Text preprocessing and cleaning utilities"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove special characters but keep sentence structure
        text = re.sub(r'[^\w\s\.,!?\-\']', '', text)
        
        return text
    
    @staticmethod
    def split_into_sentences(text: str) -> List[str]:
        """
        Split text into sentences
        
        Args:
            text: Text to split
            
        Returns:
            List of sentences
        """
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    @staticmethod
    def split_into_paragraphs(text: str) -> List[str]:
        """
        Split text into paragraphs
        
        Args:
            text: Text to split
            
        Returns:
            List of paragraphs
        """
        paragraphs = text.split('\n\n')
        return [p.strip() for p in paragraphs if p.strip()]
    
    @staticmethod
    def create_sliding_window(text: str, 
                             window_size: int = 384,
                             stride: int = 128) -> List[str]:
        """
        Create sliding windows of text
        
        Args:
            text: Text to window
            window_size: Size of each window
            stride: Number of tokens to advance each window
            
        Returns:
            List of text windows
        """
        words = text.split()
        windows = []
        
        for i in range(0, len(words), stride):
            window = ' '.join(words[i:i + window_size])
            if window.strip():
                windows.append(window)
        
        return windows
    
    @staticmethod
    def validate_question(question: str) -> Tuple[bool, str]:
        """
        Validate question format
        
        Args:
            question: Question to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        question = question.strip()
        
        if not question:
            return False, "Question cannot be empty"
        
        if len(question) < 3:
            return False, "Question is too short"
        
        if len(question) > 1000:
            return False, "Question is too long (max 1000 characters)"
        
        return True, ""
    
    @staticmethod
    def validate_context(context: str) -> Tuple[bool, str]:
        """
        Validate context/document
        
        Args:
            context: Context to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        context = context.strip()
        
        if not context:
            return False, "Context cannot be empty"
        
        if len(context) < 10:
            return False, "Context is too short"
        
        if len(context) > 100000:
            return False, "Context is too long (max 100000 characters)"
        
        return True, ""

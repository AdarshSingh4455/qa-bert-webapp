"""BERT Question Answering Model Handler"""

import logging
import torch
from transformers import AutoTokenizer, AutoModelForQuestionAnswering

logger = logging.getLogger(__name__)

class BERTQAModel:
    """Load and manage BERT model for question answering"""
    
    def __init__(self, model_name="deepset/roberta-base-squad2"):
        """
        Initialize BERT QA Model
        
        Args:
            model_name: Pre-trained model name from Hugging Face Hub
        """
        self.model_name = model_name
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForQuestionAnswering.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()
            logger.info(f"Successfully loaded model: {model_name}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def get_tokenizer(self):
        """Get the tokenizer instance"""
        return self.tokenizer
    
    def get_model(self):
        """Get the model instance"""
        return self.model
    
    def get_device(self):
        """Get the device (cuda/cpu)"""
        return self.device

# Global model instance
_model_instance = None

def load_model(model_name="deepset/roberta-base-squad2"):
    """Load or get cached model instance"""
    global _model_instance
    if _model_instance is None:
        _model_instance = BERTQAModel(model_name)
    return _model_instance

def get_model():
    """Get cached model instance"""
    return _model_instance

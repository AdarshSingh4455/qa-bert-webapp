"""Question Answering Inference Pipeline"""

import logging
import torch
import numpy as np
from typing import Dict, List, Tuple
from .bert_qa import get_model

logger = logging.getLogger(__name__)

class QAPipeline:
    """Question Answering Pipeline using BERT"""
    
    def __init__(self, max_seq_length=384, doc_stride=128):
        """
        Initialize QA Pipeline
        
        Args:
            max_seq_length: Maximum sequence length for tokenizer
            doc_stride: Stride for sliding window approach
        """
        self.model_handler = get_model()
        self.max_seq_length = max_seq_length
        self.doc_stride = doc_stride
        
        if self.model_handler is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
    
    def predict(self, 
                context: str, 
                question: str, 
                top_k: int = 1) -> List[Dict]:
        """
        Predict answer to question given context
        
        Args:
            context: Reference text/paragraph
            question: Question to answer
            top_k: Number of top predictions to return
            
        Returns:
            List of predictions with score, answer, and position info
        """
        try:
            model = self.model_handler.get_model()
            tokenizer = self.model_handler.get_tokenizer()
            device = self.model_handler.get_device()
            
            # Tokenize inputs - using modern tokenizer syntax
            inputs = tokenizer(
                question,
                context,
                add_special_tokens=True,
                return_tensors="pt",
                max_length=self.max_seq_length,
                truncation=True,
                padding="max_length"
            )
            
            input_ids = inputs["input_ids"].to(device)
            attention_mask = inputs["attention_mask"].to(device)
            
            # Get predictions
            with torch.no_grad():
                outputs = model(
                    input_ids=input_ids,
                    attention_mask=attention_mask
                )
            
            start_logits = outputs.start_logits[0].cpu().numpy()
            end_logits = outputs.end_logits[0].cpu().numpy()
            
            # Get top predictions
            predictions = self._extract_answers(
                start_logits,
                end_logits,
                inputs,
                context,
                question,
                tokenizer,
                top_k
            )
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error during inference: {e}")
            return [{"error": str(e), "score": 0, "answer": "Error processing question"}]
    
    def _extract_answers(self, 
                        start_logits: np.ndarray,
                        end_logits: np.ndarray,
                        inputs: dict,
                        context: str,
                        question: str,
                        tokenizer,
                        top_k: int) -> List[Dict]:
        """Extract answer spans from logits"""
        
        input_ids = inputs["input_ids"][0].tolist()
        tokens = tokenizer.convert_ids_to_tokens(input_ids)
        
        # Get top start and end positions
        start_indices = np.argsort(start_logits)[-top_k:][::-1]
        end_indices = np.argsort(end_logits)[-top_k:][::-1]
        
        predictions = []
        
        for start_idx in start_indices:
            for end_idx in end_indices:
                if end_idx >= start_idx:
                    # Extract answer span
                    answer_tokens = tokens[start_idx:end_idx + 1]
                    answer = tokenizer.convert_tokens_to_string(answer_tokens)
                    answer = answer.replace("[CLS]", "").replace("[SEP]", "").strip()
                    
                    if answer and answer not in [pred["answer"] for pred in predictions]:
                        score = float((start_logits[start_idx] + end_logits[end_idx]) / 2)
                        predictions.append({
                            "answer": answer,
                            "score": float(1 / (1 + np.exp(-score))),  # Sigmoid normalization
                            "start": int(start_idx),
                            "end": int(end_idx)
                        })
                    
                    if len(predictions) >= top_k:
                        return predictions
        
        return predictions if predictions else [{
            "answer": "No answer found",
            "score": 0.0,
            "start": 0,
            "end": 0
        }]

# Global pipeline instance
_pipeline_instance = None

def get_pipeline(max_seq_length=384, doc_stride=128):
    """Get or create global pipeline instance"""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = QAPipeline(max_seq_length, doc_stride)
    return _pipeline_instance

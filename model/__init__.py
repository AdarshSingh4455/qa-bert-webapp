"""BERT QA Model Package"""

from .bert_qa import load_model, get_model
from .inference import get_pipeline

__all__ = ["load_model", "get_model", "get_pipeline"]

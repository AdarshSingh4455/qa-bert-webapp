"""API Routes for Question Answering"""

import logging
from flask import Blueprint, request, jsonify, current_app
from model import load_model, get_pipeline
from utils import TextPreprocessor

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger(__name__)

@api_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "message": "QA API is running"
    }), 200

@api_bp.route("/ask", methods=["POST"])
def ask_question():
    """
    Main QA endpoint
    
    Request JSON:
    {
        "context": "paragraph text",
        "question": "what is...?"
    }
    
    Response JSON:
    {
        "success": true,
        "answer": "answer text",
        "confidence": 0.95,
        "alternatives": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        context = data.get("context", "").strip()
        question = data.get("question", "").strip()
        
        # Validate inputs
        is_valid_q, error_q = TextPreprocessor.validate_question(question)
        is_valid_c, error_c = TextPreprocessor.validate_context(context)
        
        if not is_valid_q:
            return jsonify({
                "success": False,
                "error": f"Invalid question: {error_q}"
            }), 400
        
        if not is_valid_c:
            return jsonify({
                "success": False,
                "error": f"Invalid context: {error_c}"
            }), 400
        
        # Get predictions
        pipeline = get_pipeline()
        predictions = pipeline.predict(context, question, top_k=3)
        
        if not predictions or "error" in predictions[0]:
            return jsonify({
                "success": False,
                "error": "Unable to find an answer",
                "details": predictions[0].get("error") if predictions else "Unknown error"
            }), 500
        
        # Format response
        main_answer = predictions[0]
        alternatives = predictions[1:] if len(predictions) > 1 else []
        
        response = {
            "success": True,
            "answer": main_answer["answer"],
            "confidence": round(main_answer["score"], 4),
            "alternatives": [
                {
                    "answer": alt["answer"],
                    "confidence": round(alt["score"], 4)
                }
                for alt in alternatives
            ],
            "context_snippet": context[:100] + "..." if len(context) > 100 else context
        }
        
        logger.info(f"Successfully answered question: {question[:50]}...")
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error in /ask endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": "Internal server error",
            "details": str(e) if current_app.debug else ""
        }), 500

@api_bp.route("/batch", methods=["POST"])
def batch_ask():
    """
    Batch QA endpoint for multiple questions
    
    Request JSON:
    {
        "context": "paragraph text",
        "questions": ["question1", "question2", ...]
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"success": False, "error": "No JSON data provided"}), 400
        
        context = data.get("context", "").strip()
        questions = data.get("questions", [])
        
        # Validate context
        is_valid_c, error_c = TextPreprocessor.validate_context(context)
        if not is_valid_c:
            return jsonify({"success": False, "error": f"Invalid context: {error_c}"}), 400
        
        # Validate questions
        if not isinstance(questions, list) or len(questions) == 0:
            return jsonify({"success": False, "error": "Questions must be a non-empty list"}), 400
        
        if len(questions) > 10:
            return jsonify({"success": False, "error": "Maximum 10 questions per request"}), 400
        
        # Get pipeline
        pipeline = get_pipeline()
        
        # Process each question
        results = []
        for question in questions:
            is_valid_q, error_q = TextPreprocessor.validate_question(question)
            
            if not is_valid_q:
                results.append({
                    "question": question,
                    "success": False,
                    "error": f"Invalid question: {error_q}"
                })
                continue
            
            try:
                predictions = pipeline.predict(context, question, top_k=1)
                
                if predictions and "error" not in predictions[0]:
                    results.append({
                        "question": question,
                        "success": True,
                        "answer": predictions[0]["answer"],
                        "confidence": round(predictions[0]["score"], 4)
                    })
                else:
                    results.append({
                        "question": question,
                        "success": False,
                        "error": "Unable to find answer"
                    })
            except Exception as e:
                results.append({
                    "question": question,
                    "success": False,
                    "error": str(e)
                })
        
        return jsonify({
            "success": True,
            "count": len(results),
            "results": results
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /batch endpoint: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

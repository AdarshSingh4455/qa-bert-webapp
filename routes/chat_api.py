from flask import Blueprint, request, jsonify
from chat.groq_chat import chat_with_ai

chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json()

    message = data.get("message")

    if not message:
        return jsonify({
            "error": "Message required"
        }), 400

    reply = chat_with_ai(message)

    return jsonify({
        "reply": reply
    })
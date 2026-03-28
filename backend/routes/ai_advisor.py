import os
import logging
from flask import Blueprint, jsonify, request
from validators.request_validator import validate_ai_input

logger = logging.getLogger(__name__)

ai_bp = Blueprint('ai', __name__)

SYSTEM_PROMPT = (
    "You are a helpful academic advisor for the Smart Course Planner system.\n"
    "RULES:\n"
    "1. NEVER suggest actions that violate prerequisites or credit limits.\n"
    "2. You cannot modify the database or the student's plan directly.\n"
    "3. Start every response with 'Yes' or 'No', followed by your explanation.\n"
    "4. Use the provided current_plan JSON to tailor recommendations.\n"
    "5. If the question is outside academic planning, respond: "
    "'I can only help with course planning questions.'\n"
    "6. Keep responses concise (under 150 words).\n"
)


@ai_bp.route('/', methods=['POST'])
def advise():
    data = request.json
    is_valid, result = validate_ai_input(data)
    if not is_valid:
        return jsonify(result), 400

    query = result['query']
    current_plan = result['plan']

    api_key = os.environ.get('OPENAI_API_KEY')
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT + "\nCurrent plan: " + str(current_plan)},
                    {"role": "user", "content": query}
                ],
                max_tokens=200,
                temperature=0.3,
            )
            return jsonify({'response': response.choices[0].message.content}), 200
        except Exception as e:
            logger.error("AI API error: %s", e)
            return jsonify({'error': 'AI service unavailable. Try again later.'}), 503

    # Safe mock fallback
    logger.info("AI advisor mock response for query: %s", query)
    return jsonify({
        'response': (
            f"Yes, I can help with that. Regarding '{query}': "
            "Please ensure all prerequisites are met before adding courses. "
            "The validation engine enforces credit limits of 18 credits per semester. "
            "Check the prerequisite chain in the course catalog for details."
        )
    }), 200

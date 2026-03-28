"""
Centralized request validation helpers.

These functions validate incoming API data and return structured errors
to prevent misuse and ensure type safety at the API boundary.
"""


def validate_plan_input(data):
    """
    Validate the POST /api/plans/ request body.
    Returns (is_valid, error_dict).
    """
    if not data or not isinstance(data, dict):
        return False, {'error': 'Request body must be a JSON object', 'field': None}

    semester = data.get('semester')
    course_id = data.get('course_id')

    if not semester or not isinstance(semester, str):
        return False, {'error': 'semester is required and must be a string', 'field': 'semester'}

    if not course_id or not isinstance(course_id, str):
        return False, {'error': 'course_id is required and must be a string', 'field': 'course_id'}

    semester = semester.strip()
    if len(semester) < 3 or len(semester) > 30:
        return False, {'error': 'semester must be between 3 and 30 characters', 'field': 'semester'}

    course_id = course_id.strip()
    if len(course_id) < 2 or len(course_id) > 20:
        return False, {'error': 'course_id must be between 2 and 20 characters', 'field': 'course_id'}

    return True, {'semester': semester, 'course_id': course_id}


def validate_ai_input(data):
    """
    Validate the POST /api/ai-advisor/ request body.
    Returns (is_valid, error_dict).
    """
    if not data or not isinstance(data, dict):
        return False, {'error': 'Request body must be a JSON object', 'field': None}

    query = data.get('query')
    if not query or not isinstance(query, str):
        return False, {'error': 'query is required and must be a string', 'field': 'query'}

    query = query.strip()
    if len(query) < 2:
        return False, {'error': 'query must be at least 2 characters', 'field': 'query'}

    if len(query) > 500:
        return False, {'error': 'query must be at most 500 characters', 'field': 'query'}

    return True, {'query': query, 'plan': data.get('plan')}


def validate_plan_list(data):
    """
    Validate the POST /api/plans/validate request body.
    Returns (is_valid, error_dict).
    """
    if not data or not isinstance(data, list):
        return False, {'error': 'Request body must be a JSON array of {semester, course_id}'}

    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            return False, {'error': f'Entry at index {i} must be a JSON object'}
        if not entry.get('course_id') or not isinstance(entry.get('course_id'), str):
            return False, {'error': f'Entry at index {i} missing valid course_id'}
        if not entry.get('semester') or not isinstance(entry.get('semester'), str):
            return False, {'error': f'Entry at index {i} missing valid semester'}

    return True, None

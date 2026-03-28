import logging
from flask import Blueprint, jsonify, request
from models.plan import Plan
from models.course import Course, Prerequisite
from models import db
from validators.course_validator import CourseValidator
from validators.request_validator import validate_plan_input, validate_plan_list

logger = logging.getLogger(__name__)

plans_bp = Blueprint('plans', __name__)


@plans_bp.route('/', methods=['GET'])
def get_plans():
    plans = Plan.query.all()
    return jsonify([plan.to_dict() for plan in plans]), 200


@plans_bp.route('/', methods=['POST'])
def add_to_plan():
    data = request.json
    is_valid, result = validate_plan_input(data)
    if not is_valid:
        logger.warning("Invalid plan input: %s", result)
        return jsonify(result), 400

    semester = result['semester']
    course_id = result['course_id']

    course = Course.query.get(course_id)
    if not course:
        logger.warning("Course not found: %s", course_id)
        return jsonify({'error': f'Course not found: {course_id}'}), 404

    all_plans = Plan.query.all()

    # Duplicate check
    if any(p.course_id == course_id for p in all_plans):
        logger.info("Duplicate course rejected: %s", course_id)
        return jsonify({'error': 'Course already in plan'}), 400

    # Prerequisite check
    completed_course_ids = [p.course_id for p in all_plans]
    is_valid, error_msg = CourseValidator.validate_prerequisites(course, completed_course_ids)
    if not is_valid:
        logger.info("Prerequisite check failed for %s: %s", course_id, error_msg)
        return jsonify({'error': error_msg}), 400

    # Credit limit check
    semester_plans = [p for p in all_plans if p.semester == semester]
    current_credits = sum(p.course.credits for p in semester_plans if p.course)
    is_valid, error_msg = CourseValidator.validate_credit_limit(current_credits, course.credits)
    if not is_valid:
        logger.info("Credit limit exceeded for %s in %s: %s", course_id, semester, error_msg)
        return jsonify({'error': error_msg}), 400

    new_plan = Plan(semester=semester, course_id=course_id)
    db.session.add(new_plan)
    db.session.commit()

    logger.info("Course %s added to plan for semester %s", course_id, semester)
    return jsonify(new_plan.to_dict()), 201


@plans_bp.route('/<int:plan_id>', methods=['DELETE'])
def remove_from_plan(plan_id):
    plan = Plan.query.get(plan_id)
    if not plan:
        return jsonify({'error': 'Plan entry not found'}), 404

    # Safety: prevent removing a course if other planned courses depend on it
    course_id = plan.course_id
    all_plans = Plan.query.all()
    for other_plan in all_plans:
        if other_plan.id == plan_id:
            continue
        other_course = other_plan.course
        if other_course:
            prereq_ids = [p.prereq_id for p in other_course.prerequisites]
            if course_id in prereq_ids:
                logger.info("Cannot remove %s: %s depends on it", course_id, other_course.id)
                return jsonify({
                    'error': f'Cannot remove {course_id}: {other_course.id} depends on it as a prerequisite. Remove {other_course.id} first.'
                }), 400

    db.session.delete(plan)
    db.session.commit()

    logger.info("Plan entry %s (course %s) removed", plan_id, course_id)
    return jsonify({'message': 'Removed successfully'}), 200


@plans_bp.route('/validate', methods=['POST'])
def validate_plan():
    """Validate an entire plan submitted as a list of {semester, course_id}."""
    data = request.json
    is_valid, err = validate_plan_list(data)
    if not is_valid:
        return jsonify(err), 400

    errors = []
    seen_courses = []

    for entry in data:
        course_id = entry['course_id'].strip()
        course = Course.query.get(course_id)
        if not course:
            errors.append({'course_id': course_id, 'error': 'Course not found'})
            continue

        ok, msg = CourseValidator.validate_prerequisites(course, seen_courses)
        if not ok:
            errors.append({'course_id': course_id, 'error': msg})

        seen_courses.append(course_id)

    if errors:
        return jsonify({'valid': False, 'errors': errors}), 400

    return jsonify({'valid': True, 'message': 'Plan is valid'}), 200

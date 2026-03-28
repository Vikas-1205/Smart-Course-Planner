import pytest
from app import create_app
from models import db
from models.course import Course, Prerequisite
from validators.course_validator import CourseValidator
from validators.request_validator import validate_plan_input, validate_ai_input, validate_plan_list


@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'TESTING': True,
    })

    with app.app_context():
        db.drop_all()
        db.create_all()

        c1 = Course(id='CS101', name='Intro to CS', credits=3)
        c2 = Course(id='CS102', name='Data Structures', credits=4)
        c3 = Course(id='CS201', name='Algorithms', credits=4)

        db.session.add_all([c1, c2, c3])
        db.session.commit()

        p1 = Prerequisite(course_id='CS102', prereq_id='CS101')
        p2 = Prerequisite(course_id='CS201', prereq_id='CS102')

        db.session.add_all([p1, p2])
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# === Validator Unit Tests ===

def test_prerequisite_missing(app):
    """CS201 requires CS102; only CS101 completed -> fail."""
    with app.app_context():
        course = Course.query.get('CS201')
        ok, msg = CourseValidator.validate_prerequisites(course, ['CS101'])
        assert not ok
        assert 'CS102' in msg


def test_prerequisite_pass(app):
    """CS201 requires CS102; both CS101 + CS102 completed -> pass."""
    with app.app_context():
        course = Course.query.get('CS201')
        ok, _ = CourseValidator.validate_prerequisites(course, ['CS101', 'CS102'])
        assert ok


def test_credit_limit_exceeded():
    ok, msg = CourseValidator.validate_credit_limit(15, 4, max_credits=18)
    assert not ok
    assert 'Exceeds' in msg


def test_credit_limit_ok():
    ok, _ = CourseValidator.validate_credit_limit(14, 4, max_credits=18)
    assert ok


# === Request Validator Unit Tests ===

def test_validate_plan_input_empty():
    ok, err = validate_plan_input(None)
    assert not ok
    assert 'JSON object' in err['error']


def test_validate_plan_input_missing_semester():
    ok, err = validate_plan_input({'course_id': 'CS101'})
    assert not ok
    assert err['field'] == 'semester'


def test_validate_plan_input_missing_course_id():
    ok, err = validate_plan_input({'semester': 'Fall 2024'})
    assert not ok
    assert err['field'] == 'course_id'


def test_validate_plan_input_valid():
    ok, result = validate_plan_input({'semester': 'Fall 2024', 'course_id': 'CS101'})
    assert ok
    assert result['semester'] == 'Fall 2024'


def test_validate_ai_input_empty():
    ok, err = validate_ai_input(None)
    assert not ok


def test_validate_ai_input_short_query():
    ok, err = validate_ai_input({'query': 'a'})
    assert not ok
    assert 'at least 2' in err['error']


def test_validate_ai_input_valid():
    ok, result = validate_ai_input({'query': 'Can I take CS201?'})
    assert ok
    assert result['query'] == 'Can I take CS201?'


def test_validate_plan_list_invalid():
    ok, err = validate_plan_list("not a list")
    assert not ok


def test_validate_plan_list_valid():
    ok, _ = validate_plan_list([{'semester': 'Fall 2024', 'course_id': 'CS101'}])
    assert ok


# === API Integration Tests ===

def test_get_courses(client):
    resp = client.get('/api/courses/')
    assert resp.status_code == 200
    assert len(resp.get_json()) == 3


def test_get_single_course(client):
    resp = client.get('/api/courses/CS101')
    assert resp.status_code == 200
    assert resp.get_json()['name'] == 'Intro to CS'


def test_get_course_not_found(client):
    resp = client.get('/api/courses/INVALID')
    assert resp.status_code == 404


def test_add_course_to_plan(client):
    resp = client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS101'})
    assert resp.status_code == 201


def test_add_duplicate_course(client):
    client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS101'})
    resp = client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS101'})
    assert resp.status_code == 400
    assert 'already' in resp.get_json()['error'].lower()


def test_add_course_missing_prereq(client):
    resp = client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS102'})
    assert resp.status_code == 400
    assert 'prerequisite' in resp.get_json()['error'].lower()


def test_remove_course_from_plan(client):
    resp = client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS101'})
    plan_id = resp.get_json()['id']
    resp = client.delete(f'/api/plans/{plan_id}')
    assert resp.status_code == 200


def test_remove_dependency_blocked(client):
    """Cannot remove CS101 if CS102 depends on it."""
    client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS101'})
    client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'CS102'})
    # Try to remove CS101 while CS102 depends on it
    plans = client.get('/api/plans/').get_json()
    cs101_plan = next(p for p in plans if p['course'] and p['course']['id'] == 'CS101')
    resp = client.delete(f'/api/plans/{cs101_plan["id"]}')
    assert resp.status_code == 400
    assert 'depends' in resp.get_json()['error'].lower()


def test_add_course_empty_body(client):
    resp = client.post('/api/plans/', json=None)
    assert resp.status_code in (400, 415)


def test_add_course_wrong_types(client):
    resp = client.post('/api/plans/', json={'semester': 123, 'course_id': 'CS101'})
    assert resp.status_code == 400


def test_add_course_not_found(client):
    resp = client.post('/api/plans/', json={'semester': 'Fall 2024', 'course_id': 'INVALID'})
    assert resp.status_code == 404


def test_ai_advisor_mock(client):
    resp = client.post('/api/ai-advisor/', json={'query': 'Can I take CS201?'})
    assert resp.status_code == 200
    assert 'response' in resp.get_json()


def test_ai_advisor_empty_query(client):
    resp = client.post('/api/ai-advisor/', json={'query': ''})
    assert resp.status_code == 400


def test_validate_plan_endpoint(client):
    resp = client.post('/api/plans/validate', json=[
        {'semester': 'Fall 2024', 'course_id': 'CS101'},
        {'semester': 'Fall 2024', 'course_id': 'CS102'}
    ])
    assert resp.status_code == 200
    assert resp.get_json()['valid'] is True


def test_validate_plan_endpoint_fails(client):
    resp = client.post('/api/plans/validate', json=[
        {'semester': 'Fall 2024', 'course_id': 'CS102'}
    ])
    assert resp.status_code == 400
    assert resp.get_json()['valid'] is False

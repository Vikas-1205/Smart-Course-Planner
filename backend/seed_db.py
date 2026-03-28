from app import create_app
from models import db
from models.course import Course, Prerequisite

app = create_app()
with app.app_context():
    if not Course.query.first():
        c1 = Course(id='CS101', name='Intro to CS', credits=3)
        c2 = Course(id='CS102', name='Data Structures', credits=4)
        c3 = Course(id='CS201', name='Algorithms', credits=4)
        db.session.add_all([c1, c2, c3])
        db.session.commit()
        
        p1 = Prerequisite(course_id='CS102', prereq_id='CS101')
        p2 = Prerequisite(course_id='CS201', prereq_id='CS102')
        db.session.add_all([p1, p2])
        db.session.commit()
        print("Database seeded!")
    else:
        print("Database already seeded.")

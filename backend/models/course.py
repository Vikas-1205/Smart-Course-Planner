from . import db

class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    
    prerequisites = db.relationship('Prerequisite', foreign_keys='Prerequisite.course_id', backref='course', lazy='subquery')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'credits': self.credits,
            'prerequisites': [p.prereq_id for p in self.prerequisites]
        }

class Prerequisite(db.Model):
    __tablename__ = 'prerequisites'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.String(20), db.ForeignKey('courses.id'), nullable=False)
    prereq_id = db.Column(db.String(20), db.ForeignKey('courses.id'), nullable=False)
    
    prereq_course = db.relationship('Course', foreign_keys=[prereq_id])

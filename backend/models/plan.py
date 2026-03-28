from . import db

class Plan(db.Model):
    __tablename__ = 'plans'
    id = db.Column(db.Integer, primary_key=True)
    semester = db.Column(db.String(20), nullable=False)
    course_id = db.Column(db.String(20), db.ForeignKey('courses.id'), nullable=False)
    
    course = db.relationship('Course', backref='plans')

    def to_dict(self):
        return {
            'id': self.id,
            'semester': self.semester,
            'course': self.course.to_dict() if self.course else None
        }

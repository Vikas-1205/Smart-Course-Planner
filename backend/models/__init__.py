from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .course import Course, Prerequisite
from .plan import Plan

# app/models.py
from flask_bcrypt import generate_password_hash, check_password_hash
from sqlalchemy.orm import validates
from sqlalchemy.sql import func
from . import db


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('learner', 'teacher'), nullable=False, default='learner')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password).decode('utf8')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Topic(db.Model):
    __tablename__ = 'topics'
    id = db.Column(db.String(10), primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Prerequisite(db.Model):
    __tablename__ = 'prerequisites'
    from_topic_id = db.Column(db.String(10), db.ForeignKey('topics.id', ondelete='CASCADE'), primary_key=True)
    to_topic_id = db.Column(db.String(10), db.ForeignKey('topics.id', ondelete='CASCADE'), primary_key=True)

    @validates('to_topic_id')
    def validate_no_self_loop(self, key, to_topic_id):
        if to_topic_id == self.from_topic_id:
            raise ValueError("A topic cannot be a prerequisite for itself.")
        return to_topic_id

class LearnerProficiency(db.Model):
    __tablename__ = 'learner_proficiency'
    learner_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    topic_id = db.Column(db.String(10), db.ForeignKey('topics.id'), primary_key=True)
    score = db.Column(db.Float, default=0.0)

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.Integer, primary_key=True)
    learner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    topic_id = db.Column(db.String(10), db.ForeignKey('topics.id'), nullable=False)
    activity_type = db.Column(
        db.Enum('reading', 'coding', 'discussion', 'quiz'),
        nullable=False
    )
    created_at = db.Column(db.DateTime, server_default=func.now())
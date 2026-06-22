from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    security_question = db.Column(db.String(200), nullable=False)
    security_answer_hash = db.Column(db.String(200), nullable=False)
    profile_pic = db.Column(db.String(100), default='default.png')
    
    # Interview Setup Details
    interview_date = db.Column(db.Date, nullable=True)
    company_name = db.Column(db.String(100), nullable=True)
    experience_level = db.Column(db.String(50), nullable=True) # Fresher or Experienced
    daily_hours = db.Column(db.Float, default=2.0)
    skill_level = db.Column(db.String(50), nullable=True) # Beginner, Intermediate, Advanced
    setup_completed = db.Column(db.Boolean, default=False)
    
    # Trial Diagnostic & Time Slot Details
    diagnostic_score = db.Column(db.Integer, nullable=True)
    analyzed_condition = db.Column(db.String(100), nullable=True)
    analyzed_stability = db.Column(db.String(100), nullable=True)
    preferred_study_time = db.Column(db.String(50), default="09:00 AM - 11:00 AM")
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    tasks = db.relationship('Task', backref='user', lazy=True, cascade='all, delete-orphan')
    study_plans = db.relationship('StudyPlan', backref='user', lazy=True, cascade='all, delete-orphan')
    notes = db.relationship('Note', backref='user', lazy=True, cascade='all, delete-orphan')
    mock_interviews = db.relationship('MockInterview', backref='user', lazy=True, cascade='all, delete-orphan')
    analytics = db.relationship('Analytics', backref='user', lazy=True, cascade='all, delete-orphan')
    reports = db.relationship('Report', backref='user', lazy=True, cascade='all, delete-orphan')
    submissions = db.relationship('ChallengeSubmission', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def set_security_answer(self, answer):
        self.security_answer_hash = generate_password_hash(answer.strip().lower())

    def check_security_answer(self, answer):
        return check_password_hash(self.security_answer_hash, answer.strip().lower())

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(20), default='Medium') # High, Medium, Low
    deadline = db.Column(db.Date, nullable=True)
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StudyPlan(db.Model):
    __tablename__ = 'study_plans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    day_number = db.Column(db.Integer, nullable=False) # Day 1 to 30
    week_number = db.Column(db.Integer, nullable=False) # Week 1 to 4
    date = db.Column(db.Date, nullable=False)
    topic = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    hours_allocated = db.Column(db.Float, default=2.0)
    resources = db.Column(db.Text, nullable=True) # JSON stored as string: list of {"name": "...", "link": "..."}
    is_completed = db.Column(db.Boolean, default=False)
    
    @property
    def resources_list(self):
        try:
            return json.loads(self.resources) if self.resources else []
        except:
            return []

class CodingChallenge(db.Model):
    __tablename__ = 'coding_challenges'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False) # Python, SQL, DSA
    difficulty = db.Column(db.String(20), nullable=False) # Easy, Medium, Hard
    description = db.Column(db.Text, nullable=False)
    code_template = db.Column(db.Text, nullable=True)
    test_cases = db.Column(db.Text, nullable=True) # JSON list of dicts: {"input": "...", "expected": "..."}
    solution = db.Column(db.Text, nullable=True)
    
    submissions = db.relationship('ChallengeSubmission', backref='challenge', lazy=True, cascade='all, delete-orphan')

class ChallengeSubmission(db.Model):
    __tablename__ = 'challenge_submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    challenge_id = db.Column(db.Integer, db.ForeignKey('coding_challenges.id', ondelete='CASCADE'), nullable=False)
    user_code = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Attempted') # Solved, Attempted
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Note(db.Model):
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), default='General') # Python, SQL, Flask, Frontend, General
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MockInterview(db.Model):
    __tablename__ = 'mock_interviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    category = db.Column(db.String(50), nullable=False) # Python, SQL, Flask, HTML/CSS/JS, HR, Mixed
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    questions_data = db.Column(db.Text, nullable=True) # JSON list of questions, answers, user selection
    date_taken = db.Column(db.DateTime, default=datetime.utcnow)

class Analytics(db.Model):
    __tablename__ = 'analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    study_hours_logged = db.Column(db.Float, default=0.0)
    tasks_completed = db.Column(db.Integer, default=0)
    challenges_solved = db.Column(db.Integer, default=0)

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    report_name = db.Column(db.String(150), nullable=False)
    report_type = db.Column(db.String(20), nullable=False) # PDF, Excel
    file_path = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

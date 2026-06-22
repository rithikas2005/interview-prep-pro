import os
import json
import uuid
import random
import requests
from datetime import datetime, date, timedelta
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, send_file, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Task, StudyPlan, CodingChallenge, ChallengeSubmission, Note, MockInterview, Analytics, Report
from utils.roadmap_gen import generate_roadmap
from utils.reports_gen import generate_pdf_report, generate_excel_report, generate_completion_certificate

QUESTION_POOL = {
    "q1": [
        {
            "id": "q1_a",
            "question": "What is the output of the expression <code>type(5.0)</code> in Python?",
            "options": [
                {"value": "int", "label": "&lt;class 'int'&gt;"},
                {"value": "float", "label": "&lt;class 'float'&gt;"},
                {"value": "double", "label": "&lt;class 'double'&gt;"}
            ],
            "correct": "float"
        },
        {
            "id": "q1_b",
            "question": "Which of the following is an invalid variable name in Python?",
            "options": [
                {"value": "my_var", "label": "<code>my_var</code>"},
                {"value": "2myvar", "label": "<code>2myvar</code>"},
                {"value": "_myvar", "label": "<code>_myvar</code>"}
            ],
            "correct": "2myvar"
        },
        {
            "id": "q1_c",
            "question": "What is the default return value of a Python function that does not have an explicit return statement?",
            "options": [
                {"value": "0", "label": "<code>0</code>"},
                {"value": "False", "label": "<code>False</code>"},
                {"value": "None", "label": "<code>None</code>"}
            ],
            "correct": "None"
        }
    ],
    "q2": [
        {
            "id": "q2_a",
            "question": "Which slice expression selects all elements from a Python list <code>x</code> except the last element?",
            "options": [
                {"value": "x[0:-1]", "label": "<code>x[:-1]</code>"},
                {"value": "x[0:1]", "label": "<code>x[1:]</code>"},
                {"value": "x[-1:]", "label": "<code>x[-1:]</code>"}
            ],
            "correct": "x[0:-1]"
        },
        {
            "id": "q2_b",
            "question": "How do you add an element to the end of a list in Python?",
            "options": [
                {"value": "append", "label": "<code>list.append(item)</code>"},
                {"value": "add", "label": "<code>list.add(item)</code>"},
                {"value": "insert", "label": "<code>list.insert(0, item)</code>"}
            ],
            "correct": "append"
        },
        {
            "id": "q2_c",
            "question": "What is the output of the expression <code>len({1, 2, 2, 3})</code> in Python?",
            "options": [
                {"value": "3", "label": "<code>3</code>"},
                {"value": "4", "label": "<code>4</code>"},
                {"value": "2", "label": "<code>2</code>"}
            ],
            "correct": "3"
        }
    ],
    "q3": [
        {
            "id": "q3_a",
            "question": "In SQL, which operator is typically used for wildcards and pattern matching?",
            "options": [
                {"value": "matches", "label": "<code>MATCHES</code>"},
                {"value": "contains", "label": "<code>CONTAINS</code>"},
                {"value": "like", "label": "<code>LIKE</code>"}
            ],
            "correct": "like"
        },
        {
            "id": "q3_b",
            "question": "Which SQL clause is used to filter records *after* they have been grouped / aggregated?",
            "options": [
                {"value": "where", "label": "<code>WHERE</code>"},
                {"value": "having", "label": "<code>HAVING</code>"},
                {"value": "groupby", "label": "<code>GROUP BY</code>"}
            ],
            "correct": "having"
        },
        {
            "id": "q3_c",
            "question": "Which SQL keyword is used to filter and return only unique values from a table query?",
            "options": [
                {"value": "unique", "label": "<code>UNIQUE</code>"},
                {"value": "distinct", "label": "<code>DISTINCT</code>"},
                {"value": "different", "label": "<code>DIFFERENT</code>"}
            ],
            "correct": "distinct"
        }
    ],
    "q4": [
        {
            "id": "q4_a",
            "question": "What is the correct syntax to inherit class <code>Animal</code> into a new class <code>Dog</code> in Python?",
            "options": [
                {"value": "dog(animal)", "label": "<code>class Dog(Animal):</code>"},
                {"value": "dog extends animal", "label": "<code>class Dog extends Animal {}</code>"},
                {"value": "dog:animal", "label": "<code>class Dog: public Animal</code>"}
            ],
            "correct": "dog(animal)"
        },
        {
            "id": "q4_b",
            "question": "Which constructor or initializer method is called when a new class instance object is created in Python?",
            "options": [
                {"value": "init", "label": "<code>__init__</code>"},
                {"value": "new", "label": "<code>__new__</code>"},
                {"value": "start", "label": "<code>__start__</code>"}
            ],
            "correct": "init"
        },
        {
            "id": "q4_c",
            "question": "What is the primary role of the <code>super()</code> function call in Python classes?",
            "options": [
                {"value": "super_priv", "label": "Grants superuser process privileges to execution context"},
                {"value": "parent", "label": "Returns a proxy object that delegates method calls to a parent class"},
                {"value": "destructor", "label": "Triggers immediate reference deletion of target object"}
            ],
            "correct": "parent"
        }
    ],
    "q5": [
        {
            "id": "q5_a",
            "question": "In a REST API, which HTTP request method is typically used to create a new database record?",
            "options": [
                {"value": "get", "label": "<code>GET</code>"},
                {"value": "post", "label": "<code>POST</code>"},
                {"value": "put", "label": "<code>PUT</code>"}
            ],
            "correct": "post"
        },
        {
            "id": "q5_b",
            "question": "Which HTTP status code represents a successful resource creation in REST API conventions?",
            "options": [
                {"value": "200", "label": "<code>200 OK</code>"},
                {"value": "201", "label": "<code>201 Created</code>"},
                {"value": "404", "label": "<code>404 Not Found</code>"}
            ],
            "correct": "201"
        },
        {
            "id": "q5_c",
            "question": "In a Model-View-Controller (MVC) architecture, which component handles incoming user requests and application workflow logic?",
            "options": [
                {"value": "model", "label": "Model"},
                {"value": "view", "label": "View"},
                {"value": "controller", "label": "Controller"}
            ],
            "correct": "controller"
        }
    ]
}

def find_question_by_id(qid):
    for cat in QUESTION_POOL.values():
        for q in cat:
            if q['id'] == qid:
                return q
    return None

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize DB
    db.init_app(app)
    
    # Initialize Login Manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Helper function for calculating readiness score
    def calculate_readiness(user):
        if not user.setup_completed:
            return 0
        
        # Study plan completion (40% weight)
        total_plans = StudyPlan.query.filter_by(user_id=user.id).count()
        completed_plans = StudyPlan.query.filter_by(user_id=user.id, is_completed=True).count()
        plan_factor = (completed_plans / total_plans * 40) if total_plans > 0 else 0
        
        # Task manager completion (40% weight)
        total_tasks = Task.query.filter_by(user_id=user.id).count()
        completed_tasks = Task.query.filter_by(user_id=user.id, is_completed=True).count()
        task_factor = (completed_tasks / total_tasks * 40) if total_tasks > 0 else 0
        
        # Coding challenges solved (20% weight)
        total_challenges = CodingChallenge.query.count()
        solved_challenges = db.session.query(ChallengeSubmission.challenge_id).filter_by(
            user_id=user.id, status='Solved'
        ).distinct().count()
        challenge_factor = (solved_challenges / total_challenges * 20) if total_challenges > 0 else 0
        
        return min(100, round(plan_factor + task_factor + challenge_factor))

    # Context processor to inject notification data on all pages
    @app.context_processor
    def inject_notifications():
        if not current_user.is_authenticated:
            return {
                'notifications_count': 0,
                'notifications_unread_count': 0,
                'notifications_list': []
            }
            
        notifs = []
        
        # Notification 1: Interview countdown
        if current_user.setup_completed and current_user.interview_date:
            days_left = (current_user.interview_date - date.today()).days
            if days_left > 0:
                notifs.append({
                    'title': 'Interview Countdown',
                    'message': f'{days_left} days left until your interview with {current_user.company_name}!',
                    'time': 'Just now',
                    'unread': True
                })
            elif days_left == 0:
                notifs.append({
                    'title': 'Interview Today!',
                    'message': f'Good luck! Today is your interview with {current_user.company_name}!',
                    'time': 'Just now',
                    'unread': True
                })
            else:
                notifs.append({
                    'title': 'Interview Passed',
                    'message': f'Your target interview with {current_user.company_name} has passed.',
                    'time': 'Recently',
                    'unread': False
                })
                
        # Notification 2: Daily Study schedule check
        if current_user.setup_completed:
            # Find study topic mapped to current offset from generated plans
            start_date_plan = db.session.query(db.func.min(StudyPlan.date)).filter_by(user_id=current_user.id).scalar()
            if start_date_plan:
                offset_days = (date.today() - start_date_plan).days
                day_num = max(1, min(30, offset_days + 1))
                today_plan = StudyPlan.query.filter_by(user_id=current_user.id, day_number=day_num).first()
                if today_plan and not today_plan.is_completed:
                    notifs.append({
                        'title': 'Study Task Pending',
                        'message': f"Don't forget to study today's topic: '{today_plan.topic}' ({today_plan.hours_allocated} hrs).",
                        'time': 'Today',
                        'unread': True
                    })
                    
        # Notification 3: Missed tasks / Overdue deadlines
        overdue_count = Task.query.filter(
            Task.user_id == current_user.id,
            Task.is_completed == False,
            Task.deadline < date.today()
        ).count()
        
        if overdue_count > 0:
            notifs.append({
                'title': 'Tasks Overdue',
                'message': f'You have {overdue_count} pending checklist task(s) past their deadlines.',
                'time': 'Overdue',
                'unread': True
            })
            
        unread_count = sum(1 for n in notifs if n['unread'])
        
        return {
            'notifications_count': len(notifs),
            'notifications_unread_count': unread_count,
            'notifications_list': notifs
        }

    # Helper function to log activities
    def log_activity(title, desc):
        # We can store activities inside the session to display in dashboard
        from flask import session
        if 'activities' not in session:
            session['activities'] = []
        
        session['activities'].insert(0, {
            'title': title,
            'desc': desc,
            'time': datetime.now().strftime('%H:%M')
        })
        # Keep maximum of 10 activities
        session['activities'] = session['activities'][:10]
        session.modified = True

    # ================= ROUTES =================

    # Landing Page
    @app.route('/')
    def index():
        return render_template('landing.html')

    # Register Route
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            username = request.form.get('username').strip()
            email = request.form.get('email').strip()
            password = request.form.get('password')
            security_question = request.form.get('security_question')
            security_answer = request.form.get('security_answer')
            
            # Validation
            if User.query.filter_by(username=username).first():
                flash('Username already exists. Please choose another.', 'danger')
                return redirect(url_for('register'))
            if User.query.filter_by(email=email).first():
                flash('Email is already registered.', 'danger')
                return redirect(url_for('register'))
                
            new_user = User(
                username=username,
                email=email,
                security_question=security_question
            )
            new_user.set_password(password)
            new_user.set_security_answer(security_answer)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
            
        return render_template('register.html')

    # Login Route
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            username = request.form.get('username').strip()
            password = request.form.get('password')
            remember = True if request.form.get('remember') else False
            
            user = User.query.filter_by(username=username).first()
            if not user or not user.check_password(password):
                flash('Invalid username or password.', 'danger')
                return redirect(url_for('login'))
                
            login_user(user, remember=remember)
            log_activity("User Logged In", "Successfully signed into dashboard session.")
            return redirect(url_for('dashboard'))
            
        return render_template('login.html')

    # Logout Route
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Logged out successfully.', 'success')
        return redirect(url_for('index'))

    # Onboarding Gate to enforce Free Trial Diagnostic Test first
    @app.before_request
    def force_setup():
        if current_user.is_authenticated:
            # Endpoints that are accessible without having completed the onboarding setup
            allowed = ['diagnostic_trial', 'trial_diagnostic', 'roadmap_preview', 'register_trial', 'logout', 'static', 'profile', 'update_profile_pic', 'update_profile_details', 'update_password', 'update_security', 'coding_practice', 'analytics']
            if not request.endpoint:
                return
            if not current_user.setup_completed and request.endpoint not in allowed:
                return redirect(url_for('diagnostic_trial'))

    # Public Syllabus Preview Route
    @app.route('/roadmap-preview')
    def roadmap_preview():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return render_template('roadmap_preview.html', start_date=date.today())

    # Free Trial Diagnostic Test Route
    @app.route('/trial-diagnostic', methods=['GET', 'POST'], endpoint='trial_diagnostic')
    @app.route('/diagnostic-trial', methods=['GET', 'POST'])
    def diagnostic_trial():
        if current_user.is_authenticated:
            if current_user.setup_completed:
                return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            # Retrieve timing slot
            time_slot = request.form.get('time_slot', '09:00 AM - 11:00 AM')
            
            # Compute score from randomized active questions
            score = 0
            selected_ids = session.get('diagnostic_questions', ['q1_a', 'q2_a', 'q3_a', 'q4_a', 'q5_a'])
            ans_keys = ['q1', 'q2', 'q3', 'q4', 'q5']
            
            for idx, qid in enumerate(selected_ids):
                q_obj = find_question_by_id(qid)
                if q_obj:
                    user_ans = request.form.get(ans_keys[idx])
                    if user_ans == q_obj['correct']:
                        score += 20
            
            # Analyze user state: condition and stability
            if score <= 40:
                skill_lvl = 'Beginner'
                condition = 'Needs Python Core Basics Review'
                stability = 'Low / Developing Foundation'
            elif score <= 80:
                skill_lvl = 'Intermediate'
                condition = 'Competent in core syntax, needs Flask REST API integration'
                stability = 'Moderate / Consistent'
            else:
                skill_lvl = 'Advanced'
                condition = 'Ready for Complex OOP, databases, and MVC design structures'
                stability = 'Highly Stable'
                
            if current_user.is_authenticated:
                # Log Diagnostics and automatically configure roadmap
                current_user.diagnostic_score = score
                current_user.analyzed_condition = condition
                current_user.analyzed_stability = stability
                current_user.skill_level = skill_lvl
                current_user.experience_level = 'Fresher'
                current_user.company_name = 'Full Stack Tech Corp'
                current_user.interview_date = date.today() + timedelta(days=30)
                current_user.daily_hours = 2.0 # 2 hours of daily practice
                current_user.preferred_study_time = time_slot
                current_user.setup_completed = True
                
                # Clear any stale study plans
                StudyPlan.query.filter_by(user_id=current_user.id).delete()
                
                # Generate roadmap
                plans_dict = generate_roadmap(
                    current_user.id,
                    date.today(),
                    (date.today() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    'Fresher',
                    2.0,
                    skill_lvl
                )
                
                for p in plans_dict:
                    db_plan = StudyPlan(
                        user_id=p['user_id'],
                        day_number=p['day_number'],
                        week_number=p['week_number'],
                        date=p['date'],
                        topic=p['topic'],
                        description=p['description'],
                        hours_allocated=p['hours_allocated'],
                        resources=p['resources'],
                        is_completed=p['is_completed']
                    )
                    db.session.add(db_plan)
                    
                db.session.commit()
                
                log_activity("Diagnostics Completed", f"Trial analysis: Score {score}%, Condition: {condition}, Stability: {stability}.")
                flash(f"Diagnostics complete! Condition: '{condition}', Stability: '{stability}'. Study plan generated.", 'success')
                return redirect(url_for('dashboard'))
            else:
                # Store in session for guest and redirect to registration
                session['trial_score'] = score
                session['trial_skill_level'] = skill_lvl
                session['trial_condition'] = condition
                session['trial_stability'] = stability
                session['trial_time_slot'] = time_slot
                session.modified = True
                return redirect(url_for('register_trial'))
            
        time_slot = request.args.get('time_slot', '09:00 AM - 11:00 AM')
        
        # Select 5 random questions, one from each category
        selected_questions = [
            random.choice(QUESTION_POOL['q1']),
            random.choice(QUESTION_POOL['q2']),
            random.choice(QUESTION_POOL['q3']),
            random.choice(QUESTION_POOL['q4']),
            random.choice(QUESTION_POOL['q5'])
        ]
        # Shuffle the questions list to randomize the rendering order
        random.shuffle(selected_questions)
        
        session['diagnostic_questions'] = [q['id'] for q in selected_questions]
        session.modified = True
        
        return render_template('diagnostic_trial.html', time_slot=time_slot, questions=selected_questions)

    # Post-Trial Registration Route
    @app.route('/register-trial', methods=['GET', 'POST'])
    def register_trial():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
            
        score = session.get('trial_score', 0)
        skill_level = session.get('trial_skill_level', 'Beginner')
        condition = session.get('trial_condition', 'Needs Python Core Basics Review')
        stability = session.get('trial_stability', 'Low / Developing Foundation')
        
        if request.method == 'POST':
            username = request.form.get('username').strip()
            email = request.form.get('email').strip()
            password = request.form.get('password')
            security_question = request.form.get('security_question')
            security_answer = request.form.get('security_answer')
            
            # Validation
            if User.query.filter_by(username=username).first():
                flash('Username already exists. Please choose another.', 'danger')
                return redirect(url_for('register_trial'))
            if User.query.filter_by(email=email).first():
                flash('Email is already registered.', 'danger')
                return redirect(url_for('register_trial'))
                
            new_user = User(
                username=username,
                email=email,
                security_question=security_question,
                diagnostic_score=score,
                analyzed_condition=condition,
                analyzed_stability=stability,
                skill_level=skill_level,
                experience_level='Fresher',
                company_name='Full Stack Tech Corp',
                interview_date=date.today() + timedelta(days=30),
                daily_hours=2.0,
                preferred_study_time=session.get('trial_time_slot', '09:00 AM - 11:00 AM'),
                setup_completed=True
            )
            new_user.set_password(password)
            new_user.set_security_answer(security_answer)
            
            db.session.add(new_user)
            db.session.commit() # Commit to get user ID
            
            # Generate roadmap
            plans_dict = generate_roadmap(
                new_user.id,
                date.today(),
                (date.today() + timedelta(days=30)).strftime('%Y-%m-%d'),
                'Fresher',
                2.0,
                skill_level
            )
            
            for p in plans_dict:
                db_plan = StudyPlan(
                    user_id=p['user_id'],
                    day_number=p['day_number'],
                    week_number=p['week_number'],
                    date=p['date'],
                    topic=p['topic'],
                    description=p['description'],
                    hours_allocated=p['hours_allocated'],
                    resources=p['resources'],
                    is_completed=p['is_completed']
                )
                db.session.add(db_plan)
                
            db.session.commit()
            
            # Log in user
            login_user(new_user)
            log_activity("Account Registered via Trial", f"User signed up post-trial. Diagnostic Score: {score}%")
            flash('Registration successful! Your 30-day prep roadmap is saved.', 'success')
            
            # Clear session
            session.pop('trial_score', None)
            session.pop('trial_skill_level', None)
            session.pop('trial_condition', None)
            session.pop('trial_stability', None)
            session.pop('trial_time_slot', None)
            session.modified = True
            
            return redirect(url_for('dashboard'))
            
        return render_template('register_trial.html', 
                               score=score, 
                               skill_level=skill_level, 
                               condition=condition, 
                               stability=stability)

    # Forgot Password Route
    @app.route('/forgot-password', methods=['GET', 'POST'])
    def forgot_password():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            step = int(request.form.get('step', 1))
            
            if step == 1:
                username = request.form.get('username').strip()
                user = User.query.filter_by(username=username).first()
                if not user:
                    flash('Username not found.', 'danger')
                    return render_template('forgot_password.html', step=1)
                
                return render_template('forgot_password.html', step=2, username=username, security_question=user.security_question)
                
            elif step == 2:
                username = request.form.get('username').strip()
                security_answer = request.form.get('security_answer')
                new_password = request.form.get('new_password')
                
                user = User.query.filter_by(username=username).first()
                if not user or not user.check_security_answer(security_answer):
                    flash('Incorrect answer to security question.', 'danger')
                    return redirect(url_for('forgot_password'))
                    
                user.set_password(new_password)
                db.session.commit()
                flash('Password reset successful! Please login with your new password.', 'success')
                return redirect(url_for('login'))
                
        return render_template('forgot_password.html', step=1)

    # Dashboard Route
    @app.route('/dashboard')
    @login_required
    def dashboard():
        # Load tasks
        recent_tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.is_completed.asc(), Task.deadline.asc()).limit(5).all()
        
        # Load roadmap data if setup is completed
        today_plan = None
        week_progress = {}
        roadmap_percent = 0
        counts = {
            'completed_days': 0,
            'challenges_solved': 0,
            'notes_created': 0,
            'interviews_taken': 0
        }
        
        if current_user.setup_completed:
            # Find study start date
            start_date_plan = db.session.query(db.func.min(StudyPlan.date)).filter_by(user_id=current_user.id).scalar()
            if start_date_plan:
                offset_days = (date.today() - start_date_plan).days
                day_num = max(1, min(30, offset_days + 1))
                today_plan = StudyPlan.query.filter_by(user_id=current_user.id, day_number=day_num).first()
                
            # Calculations for Weekly Roadmaps
            total_days = StudyPlan.query.filter_by(user_id=current_user.id).count()
            completed_days = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=True).count()
            roadmap_percent = round(completed_days / total_days * 100) if total_days > 0 else 0
            
            for w in [1, 2, 3, 4]:
                w_tot = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w).count()
                w_comp = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w, is_completed=True).count()
                week_progress[w] = {
                    'completed': w_comp,
                    'total': w_tot,
                    'pct': round(w_comp / w_tot * 100) if w_tot > 0 else 0
                }
                
            # Counts
            counts['completed_days'] = completed_days
            counts['challenges_solved'] = ChallengeSubmission.query.filter_by(user_id=current_user.id, status='Solved').distinct(ChallengeSubmission.challenge_id).count()
            counts['notes_created'] = Note.query.filter_by(user_id=current_user.id).count()
            counts['interviews_taken'] = MockInterview.query.filter_by(user_id=current_user.id).count()
            
        from flask import session
        activities = session.get('activities', [])
        
        readiness_score = calculate_readiness(current_user)
        
        return render_template('dashboard.html', 
                               active_page='dashboard',
                               recent_tasks=recent_tasks,
                               today_plan=today_plan,
                               week_progress=week_progress,
                               roadmap_percent=roadmap_percent,
                               counts=counts,
                               activities=activities,
                               readiness_score=readiness_score)

    # Interview Setup Route
    @app.route('/setup', methods=['GET', 'POST'])
    @login_required
    def setup():
        if request.method == 'POST':
            company_name = request.form.get('company_name').strip()
            interview_date_str = request.form.get('interview_date')
            experience_level = request.form.get('experience_level')
            daily_hours = float(request.form.get('daily_hours'))
            skill_level = request.form.get('skill_level')
            
            interview_date = datetime.strptime(interview_date_str, "%Y-%m-%d").date()
            
            # Save User configurations
            current_user.company_name = company_name
            current_user.interview_date = interview_date
            current_user.experience_level = experience_level
            current_user.daily_hours = daily_hours
            current_user.skill_level = skill_level
            current_user.setup_completed = True
            
            # Clear previous generated Study Plans
            StudyPlan.query.filter_by(user_id=current_user.id).delete()
            
            # Generate roadmap starting today
            start_date = date.today()
            plans_dict = generate_roadmap(
                current_user.id, 
                start_date, 
                interview_date_str, 
                experience_level, 
                daily_hours, 
                skill_level
            )
            
            # Save into Database
            for p in plans_dict:
                db_plan = StudyPlan(
                    user_id=p['user_id'],
                    day_number=p['day_number'],
                    week_number=p['week_number'],
                    date=p['date'],
                    topic=p['topic'],
                    description=p['description'],
                    hours_allocated=p['hours_allocated'],
                    resources=p['resources'],
                    is_completed=p['is_completed']
                )
                db.session.add(db_plan)
                
            db.session.commit()
            
            # Log Activity
            log_activity("Setup Completed", f"Generated 30-day preparation roadmap targeting {company_name}.")
            
            flash('30-Day study roadmap generated successfully!', 'success')
            return redirect(url_for('dashboard'))
            
        return render_template('setup.html', active_page='setup')

    # Study Planner Route
    @app.route('/study-planner')
    @login_required
    def study_planner():
        plans = StudyPlan.query.filter_by(user_id=current_user.id).order_by(StudyPlan.day_number.asc()).all()
        
        # Check if the user completed any day today
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        completed_today = (analytics_entry is not None and analytics_entry.study_hours_logged > 0.0)
        
        # Find first uncompleted day
        uncompleted = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=False).order_by(StudyPlan.day_number.asc()).first()
        uncompleted_day_num = uncompleted.day_number if uncompleted else None
        
        # Calculate week targets and locks
        week_targets = {}
        for w in [1, 2, 3, 4]:
            w_plans = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w).order_by(StudyPlan.day_number.asc()).all()
            if not w_plans:
                week_targets[str(w)] = {"day": 1, "locked": True, "reason": "empty"}
                continue
                
            first_day = w_plans[0].day_number
            w_uncompleted = [p for p in w_plans if not p.is_completed]
            
            if not w_uncompleted:
                # All days completed in this week: unlock and target the first day for re-viewing
                week_targets[str(w)] = {"day": first_day, "locked": False}
            else:
                first_uncomp = w_uncompleted[0].day_number
                
                # Check if this week is reachable (earlier weeks must be completed)
                earlier_uncompleted = StudyPlan.query.filter(
                    StudyPlan.user_id == current_user.id,
                    StudyPlan.week_number < w,
                    StudyPlan.is_completed == False
                ).count()
                
                if earlier_uncompleted > 0:
                    week_targets[str(w)] = {"day": first_day, "locked": True, "reason": "previous_weeks_incomplete"}
                else:
                    if completed_today:
                        # Completed a class today, so next day class is locked until tomorrow
                        w_completed = [p for p in w_plans if p.is_completed]
                        if w_completed:
                            last_comp = w_completed[-1].day_number
                            week_targets[str(w)] = {"day": last_comp, "locked": False, "next_locked": True}
                        else:
                            week_targets[str(w)] = {"day": first_day, "locked": True, "reason": "daily_limit_reached"}
                    else:
                        week_targets[str(w)] = {"day": first_uncomp, "locked": False}
                        
        # Determine current selected day
        selected_day = int(request.args.get('selected_day', 0))
        if selected_day == 0:
            if completed_today:
                # Show the day they completed today
                last_completed = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=True).order_by(StudyPlan.day_number.desc()).first()
                selected_day = last_completed.day_number if last_completed else 1
            else:
                selected_day = uncompleted_day_num if uncompleted_day_num else (plans[0].day_number if plans else 1)
                
        # Enforce lock checks on selected_day
        active_day_plan = StudyPlan.query.filter_by(user_id=current_user.id, day_number=selected_day).first()
        if active_day_plan and not active_day_plan.is_completed:
            is_first_uncompleted = (uncompleted_day_num and selected_day == uncompleted_day_num)
            if not is_first_uncompleted or completed_today:
                # Redirect to last completed day or first day
                last_completed = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=True).order_by(StudyPlan.day_number.desc()).first()
                fallback_day = last_completed.day_number if last_completed else 1
                return redirect(url_for('study_planner', selected_day=fallback_day))
                
        current_week = active_day_plan.week_number if active_day_plan else 1
        
        return render_template('study_planner.html', 
                               active_page='study_planner', 
                               plans=plans, 
                               selected_day=selected_day, 
                               active_day_plan=active_day_plan,
                               current_week=current_week,
                               completed_today=completed_today,
                               uncompleted_day_num=uncompleted_day_num,
                               week_targets=week_targets)

    # Focused Class Page Route
    @app.route('/study-planner/class/<int:day_num>')
    @login_required
    def study_class(day_num):
        plans = StudyPlan.query.filter_by(user_id=current_user.id).order_by(StudyPlan.day_number.asc()).all()
        plan = StudyPlan.query.filter_by(user_id=current_user.id, day_number=day_num).first_or_404()
        
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        completed_today = (analytics_entry is not None and analytics_entry.study_hours_logged > 0.0)
        
        uncompleted = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=False).order_by(StudyPlan.day_number.asc()).first()
        uncompleted_day_num = uncompleted.day_number if uncompleted else None
        
        # Enforce locked checks on study class
        if not plan.is_completed:
            is_first_uncompleted = (uncompleted_day_num and day_num == uncompleted_day_num)
            if not is_first_uncompleted or completed_today:
                flash("This day class is currently locked.", "warning")
                return redirect(url_for('study_planner'))
                
        week_titles = {
            1: "Week 1: Python Basics",
            2: "Week 2: Advanced Python & DB",
            3: "Week 3: Full Stack MVC (Project Level)",
            4: "Week 4: Interview Prep & System Design"
        }
        week_title = week_titles.get(plan.week_number, f"Week {plan.week_number}")
        
        return render_template('class_view.html',
                               active_page='study_planner',
                               plan=plan,
                               week_title=week_title)

    def get_llm_response(prompt, context=""):
        provider = os.environ.get('LLM_PROVIDER', 'mock').lower()
        if provider == 'mock':
            return None
            
        model = os.environ.get('LLM_MODEL', 'meta-llama/llama-3-8b-instruct:free')
        system_prompt = f"You are a helpful programming tutor. Answer the student's doubt directly and clearly. Current Context: {context}."
        
        if provider == 'openrouter':
            api_key = os.environ.get('OPENROUTER_API_KEY', '')
            if not api_key:
                return "Error: OpenRouter API key is missing. Please configure OPENROUTER_API_KEY in your .env file."
            try:
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ]
                }
                res = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data, timeout=12)
                if res.status_code == 200:
                    return res.json()['choices'][0]['message']['content']
                else:
                    return f"Error from OpenRouter (Status {res.status_code}): {res.text}"
            except Exception as e:
                return f"Error connecting to OpenRouter: {str(e)}"
                
        elif provider == 'local':
            url = os.environ.get('LOCAL_LLM_URL', 'http://localhost:11434/api/chat')
            try:
                if "/api/chat" in url:
                    data = {
                        "model": model if model != 'meta-llama/llama-3-8b-instruct:free' else 'llama3',
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": prompt}
                        ],
                        "stream": False
                    }
                    res = requests.post(url, json=data, timeout=15)
                    if res.status_code == 200:
                        return res.json()['message']['content']
                else:
                    headers = {"Content-Type": "application/json"}
                    data = {
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": prompt}
                        ]
                    }
                    res = requests.post(url, headers=headers, json=data, timeout=15)
                    if res.status_code == 200:
                        return res.json()['choices'][0]['message']['content']
                return f"Error from Local LLM (Status {res.status_code}): {res.text}"
            except Exception as e:
                return f"Error connecting to Local LLM: {str(e)}"
                
        return None

    # Class Doubt Clearing Q&A Route
    @app.route('/ask-class-doubt', methods=['POST'])
    @login_required
    def ask_class_doubt():
        data = request.get_json() or {}
        day_num = data.get('day_num')
        question = data.get('question', '').strip()
        
        if not day_num or not question:
            return jsonify({"answer": "Please ask a valid question."}), 400
            
        plan = StudyPlan.query.filter_by(user_id=current_user.id, day_number=day_num).first()
        if not plan:
            return jsonify({"answer": "Study plan not found for this day."}), 404
            
        # Hook in the dynamic LLM response if a provider is configured
        llm_response = get_llm_response(question, context=f"Topic: {plan.topic}. Day: {plan.day_number}")
        if llm_response:
            return jsonify({"answer": llm_response})
            
        clean_topic = plan.topic.split(': ')[1] if ': ' in plan.topic else plan.topic
        q_lower = question.lower()
        
        if 'why' in q_lower or 'how' in q_lower or 'explain' in q_lower or 'difference' in q_lower:
            answer = f"That's an excellent question regarding {clean_topic}! Let me clarify that. "
        else:
            answer = f"Great question about {clean_topic}! "
            
        if plan.day_number == 1:
            if 'mutable' in q_lower or 'immut' in q_lower:
                answer += "In Python, mutability refers to whether an object can be modified in place. Integers, floats, strings, and tuples are immutable; when you modify them, Python creates a new object in memory. Lists, dicts, and sets are mutable; they can be altered without creating a new memory object. Passing a mutable object as a function argument allows the function to modify the original object directly, which can cause side effects."
            elif 'intern' in q_lower or 'cache' in q_lower or 'memory' in q_lower:
                answer += "Python optimizes memory references through variable interning. For example, small integers between -5 and 256 are pre-cached, meaning different variables with the same value point to the exact same object in memory. Similarly, some strings are interned automatically to speed up comparisons."
            else:
                answer += "Remember that variables in Python are just names bound to objects in memory. The type is associated with the object, not the variable itself. This dynamic typing gives you flexibility but requires caution."
        elif plan.day_number == 2:
            if 'is' in q_lower or '==' in q_lower or 'equality' in q_lower:
                answer += "The key difference is that '==' compares the values of two objects, whereas 'is' checks if they reference the exact same object in memory. For instance, 'a == b' is True if their values are equal, but 'a is b' is only True if they share the same memory location, meaning their ids are identical."
            elif 'short' in q_lower or 'circuit' in q_lower:
                answer += "Short-circuit evaluation means logical operators 'and' and 'or' only evaluate expressions as far as necessary. For 'and', if the first expression is falsy, the result is falsy, and the second is skipped. For 'or', if the first is truthy, the second is skipped."
            else:
                answer += "In operators and expressions, ensure you check operator precedence and short-circuit logic, as interviewers frequently use these in tricky syntax questions."
        elif plan.day_number == 3:
            if 'falsy' in q_lower or 'truthy' in q_lower:
                answer += "In Python, certain values are implicitly falsy. These include None, False, numeric zero (0, 0.0), empty strings, and empty collections. Any other value is truthy. Checking an object directly, like 'if my_list:', is preferred over checking length because it uses Python's built-in truthiness."
            elif 'match' in q_lower or 'case' in q_lower or 'pattern' in q_lower:
                answer += "Structural pattern matching, introduced in Python 3.10 via 'match-case', is more powerful than a simple switch statement. It matches not only values but also structural patterns (like lists, dicts, or types) and extracts values from them directly, making complex branching cleaner than if-elif chains."
            else:
                answer += "Conditional logic evaluates variables based on their boolean truthiness. Keep your conditionals simple and direct to write clean, Pythonic code."
        elif plan.day_number == 4:
            if 'else' in q_lower:
                answer += "The loop 'else' block executes only if the loop completes its iterations normally without hitting a 'break' statement. If the loop is terminated by a 'break', the 'else' block is skipped. This is very useful for search operations where you want to execute a default action if no match was found."
            elif 'continue' in q_lower or 'break' in q_lower or 'pass' in q_lower:
                answer += "'break' terminates the loop immediately. 'continue' skips the rest of the current iteration and jumps to the next cycle. 'pass' is a syntactic placeholder that does nothing, allowing you to write empty blocks."
            else:
                answer += "When writing loops, consider time complexity (especially nested loops) and loop exit conditions to prevent infinite execution."
        elif plan.day_number == 5:
            if 'legb' in q_lower or 'scope' in q_lower:
                answer += "LEGB stands for Local, Enclosing, Global, and Built-in scope. Scoping resolution starts inside the Local function body, moves to Enclosing nested functions, then module-level Global variables, and finally Python's built-in namespace. Use the 'global' or 'nonlocal' keywords if you need to modify variables in outer scopes."
            elif 'args' in q_lower or 'kwargs' in q_lower:
                answer += "'*args' allows a function to accept any number of positional arguments, collected as a tuple. '**kwargs' accepts any number of keyword arguments, collected as a dictionary. This provides maximum flexibility for function signatures."
            else:
                answer += "Functions in Python are first-class objects, meaning they can be passed as arguments, returned from other functions, and assigned to variables."
        elif plan.day_number == 6:
            if 'concat' in q_lower or 'join' in q_lower:
                answer += "Strings are immutable. If you concatenate strings in a loop using '+', Python must allocate new memory and copy characters at every step, leading to quadratic O(N^2) time complexity. Using ''.join(list) pre-allocates the exact memory needed, running in linear O(N) time, which is much faster and memory-efficient."
            elif 'f-string' in q_lower or 'format' in q_lower:
                answer += "F-strings are evaluated at runtime. They are faster than '%' formatting or '.format()' because they are compiled into efficient bytecode instructions directly rather than calling string formatting functions."
            else:
                answer += "Python strings support slicing, which allows extracting substrings using the '[start:stop:step]' syntax. Mutating a slice is not allowed because strings are immutable."
        elif plan.day_number == 7:
            if 'tuple' in q_lower or 'list' in q_lower or 'hash' in q_lower:
                answer += "Lists are mutable dynamic arrays. Tuples are immutable and hashable, making them usable as dictionary keys. Dictionaries are highly-optimized hash tables achieving average O(1) lookup, insertion, and deletion times. Keys must be hashable and immutable."
            elif 'collision' in q_lower:
                answer += "Python dictionaries resolve hash collisions using open addressing (specifically pseudo-random probing) rather than chaining. This keeps elements in a contiguous table, maximizing processor cache efficiency."
            else:
                answer += "Understanding list, tuple, and dictionary complexity is crucial for technical interviews. Always aim to use dictionary key-value lookups to reduce search time from O(N) to O(1)."
        else:
            answer += f"For this class on {clean_topic}, it is important to focus on: 1. Clean implementation details, 2. Performance and time complexity optimization, and 3. Writing robust test cases to check edge cases. If you have specific syntax questions, let me know!"
            
        answer += " I hope this clarifies your doubt! Let me know if you want to dive deeper into any part."
        
        return jsonify({"answer": answer})

    # Toggle Study Day Route
    @app.route('/toggle-study-day/<int:day_id>', methods=['POST'])
    @login_required
    def toggle_study_day(day_id):
        plan = StudyPlan.query.filter_by(id=day_id, user_id=current_user.id).first_or_404()
        plan.is_completed = not plan.is_completed
        
        # Log study hours in Analytics table for the current date
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        
        if not analytics_entry:
            analytics_entry = Analytics(user_id=current_user.id, date=today, study_hours_logged=0.0)
            db.session.add(analytics_entry)
            
        if plan.is_completed:
            analytics_entry.study_hours_logged += plan.hours_allocated
            log_activity("Study Topic Done", f"Completed Day {plan.day_number}: {plan.topic}.")
            flash(f"Day {plan.day_number} marked completed! Added {plan.hours_allocated} study hours.", "success")
        else:
            analytics_entry.study_hours_logged = max(0.0, analytics_entry.study_hours_logged - plan.hours_allocated)
            log_activity("Study Topic Undone", f"Unmarked Day {plan.day_number}: {plan.topic}.")
            flash(f"Day {plan.day_number} marked incomplete.", "info")
            
        db.session.commit()
        return redirect(url_for('study_planner', selected_day=plan.day_number))

    # Dashboard Complete Study Day Action
    @app.route('/complete-study-day/<int:day_id>', methods=['POST'])
    @login_required
    def complete_study_day(day_id):
        plan = StudyPlan.query.filter_by(id=day_id, user_id=current_user.id).first_or_404()
        plan.is_completed = True
        
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        if not analytics_entry:
            analytics_entry = Analytics(user_id=current_user.id, date=today, study_hours_logged=0.0)
            db.session.add(analytics_entry)
            
        analytics_entry.study_hours_logged += plan.hours_allocated
        log_activity("Study Topic Done", f"Completed Day {plan.day_number}: {plan.topic}.")
        
        db.session.commit()
        flash(f"Day {plan.day_number} marked completed! Added {plan.hours_allocated} study hours.", "success")
        return redirect(url_for('dashboard'))

    # Task Manager Route
    @app.route('/task-manager')
    @login_required
    def task_manager():
        tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.is_completed.asc(), Task.deadline.asc()).all()
        return render_template('task_manager.html', active_page='tasks', tasks=tasks)

    # Add Task
    @app.route('/add-task', methods=['POST'])
    @login_required
    def add_task():
        title = request.form.get('title').strip()
        description = request.form.get('description').strip()
        priority = request.form.get('priority', 'Medium')
        deadline_str = request.form.get('deadline')
        
        deadline = None
        if deadline_str:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
            
        new_task = Task(
            user_id=current_user.id,
            title=title,
            description=description if description else None,
            priority=priority,
            deadline=deadline
        )
        db.session.add(new_task)
        db.session.commit()
        
        log_activity("Task Created", f"Added checklist task: '{title}'.")
        flash('Task added successfully.', 'success')
        return redirect(url_for('task_manager'))

    # Quick Dashboard Task Add Action
    @app.route('/add-task-dashboard', methods=['POST'])
    @login_required
    def add_task_dashboard():
        title = request.form.get('title').strip()
        new_task = Task(
            user_id=current_user.id,
            title=title,
            priority='Medium'
        )
        db.session.add(new_task)
        db.session.commit()
        
        log_activity("Task Created", f"Quick-added task: '{title}'.")
        flash('Task added successfully.', 'success')
        return redirect(url_for('dashboard'))

    # Toggle Task Status Route
    @app.route('/toggle-task/<int:task_id>', methods=['POST'])
    @login_required
    def toggle_task(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
        task.is_completed = not task.is_completed
        
        # Increment/Decrement completed tasks counter in daily analytics
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        if not analytics_entry:
            analytics_entry = Analytics(user_id=current_user.id, date=today, tasks_completed=0)
            db.session.add(analytics_entry)
            
        if task.is_completed:
            analytics_entry.tasks_completed += 1
            log_activity("Task Completed", f"Finished task checklist item: '{task.title}'.")
        else:
            analytics_entry.tasks_completed = max(0, analytics_entry.tasks_completed - 1)
            log_activity("Task Uncompleted", f"Reopened checklist item: '{task.title}'.")
            
        db.session.commit()
        return redirect(url_for('task_manager'))

    # Toggle Dashboard Task Status Action
    @app.route('/toggle-task-dashboard/<int:task_id>', methods=['POST'])
    @login_required
    def toggle_task_dashboard(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
        task.is_completed = not task.is_completed
        
        today = date.today()
        analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
        if not analytics_entry:
            analytics_entry = Analytics(user_id=current_user.id, date=today, tasks_completed=0)
            db.session.add(analytics_entry)
            
        if task.is_completed:
            analytics_entry.tasks_completed += 1
            log_activity("Task Completed", f"Finished task checklist item: '{task.title}'.")
        else:
            analytics_entry.tasks_completed = max(0, analytics_entry.tasks_completed - 1)
            log_activity("Task Uncompleted", f"Reopened checklist item: '{task.title}'.")
            
        db.session.commit()
        return redirect(url_for('dashboard'))

    # Delete Task Route
    @app.route('/delete-task/<int:task_id>', methods=['POST'])
    @login_required
    def delete_task(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
        
        # Decrement analytics if it was completed
        if task.is_completed:
            today = date.today()
            analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
            if analytics_entry:
                analytics_entry.tasks_completed = max(0, analytics_entry.tasks_completed - 1)
                
        db.session.delete(task)
        db.session.commit()
        
        log_activity("Task Deleted", f"Removed checklist item: '{task.title}'.")
        flash('Task deleted.', 'info')
        return redirect(url_for('task_manager'))

    # Coding Practice Page Route
    @app.route('/coding-practice')
    def coding_practice():
        challenges = CodingChallenge.query.all()
        
        # Selected challenge
        challenge_id = int(request.args.get('challenge_id', 0))
        active_challenge = None
        user_code_saved = None
        
        if challenge_id > 0 and current_user.is_authenticated:
            active_challenge = CodingChallenge.query.get(challenge_id)
            # Find last submission
            last_sub = ChallengeSubmission.query.filter_by(
                user_id=current_user.id, 
                challenge_id=challenge_id
            ).order_by(ChallengeSubmission.submitted_at.desc()).first()
            if last_sub:
                user_code_saved = last_sub.user_code
                
        elif challenges:
            active_challenge = challenges[0]
            
        # Get dictionary of challenge completions for the user
        user_submissions = {}
        if current_user.is_authenticated:
            subs = ChallengeSubmission.query.filter_by(user_id=current_user.id).all()
            for s in subs:
                # If already Solved, keep Solved. Otherwise keep status.
                if user_submissions.get(s.challenge_id) != 'Solved':
                    user_submissions[s.challenge_id] = s.status
                
        return render_template('coding_practice.html', 
                               active_page='coding', 
                               challenges=challenges, 
                               active_challenge=active_challenge,
                               user_code_saved=user_code_saved,
                               user_submissions=user_submissions)

    # Submit Coding Challenge Route (AJAX Sandbox Executor)
    @app.route('/submit-challenge/<int:challenge_id>', methods=['POST'])
    @login_required
    def submit_challenge(challenge_id):
        challenge = CodingChallenge.query.get_or_404(challenge_id)
        user_code = request.form.get('user_code')
        
        # Execution Sandbox
        # Build independent execution namespace
        namespace = {}
        try:
            # Compile and exec the code in the namespace
            exec(user_code, namespace)
            
            # Find the user's defined function (ignores double underscores)
            func = None
            for name, obj in namespace.items():
                if callable(obj) and not name.startswith('__'):
                    func = obj
                    break
            
            if not func:
                return jsonify({
                    'status': 'Failed',
                    'output': "Sandbox Compile Error:\nNo functions declared in your solution. Please declare the requested function."
                })
                
            # Process test cases
            test_cases = json.loads(challenge.test_cases)
            passed = 0
            logs = []
            
            for i, tc in enumerate(test_cases):
                inp_str = tc['input']
                exp_str = tc['expected']
                
                try:
                    # Evaluate strings to standard python objects
                    inp_val = eval(inp_str)
                    exp_val = eval(exp_str)
                    
                    # Run functions
                    if isinstance(inp_val, tuple):
                        res = func(*inp_val)
                    else:
                        res = func(inp_val)
                        
                    if res == exp_val:
                        passed += 1
                        logs.append(f"Test case {i+1}: PASSED (Input: {inp_str}, Output: {res})")
                    else:
                        logs.append(f"Test case {i+1}: FAILED (Input: {inp_str}, Expected: {exp_str}, Got: {res})")
                except Exception as eval_err:
                    logs.append(f"Test case {i+1}: RUNTIME ERROR ({eval_err})")
                    
            status = 'Solved' if passed == len(test_cases) else 'Attempted'
            output_msg = "\n".join(logs) + f"\n\nPassed {passed} of {len(test_cases)} test cases."
            
        except Exception as e:
            status = 'Attempted'
            output_msg = f"Compile/Runtime Error:\n{e}"
            
        # Log Submission in Database
        submission = ChallengeSubmission(
            user_id=current_user.id,
            challenge_id=challenge_id,
            user_code=user_code,
            status=status
        )
        db.session.add(submission)
        
        # Log Analytics solved counter
        if status == 'Solved':
            today = date.today()
            analytics_entry = Analytics.query.filter_by(user_id=current_user.id, date=today).first()
            if not analytics_entry:
                analytics_entry = Analytics(user_id=current_user.id, date=today, challenges_solved=0)
                db.session.add(analytics_entry)
            analytics_entry.challenges_solved += 1
            log_activity("Challenge Solved", f"Passed '{challenge.title}' compiler script.")
        else:
            log_activity("Challenge Attempted", f"Failed tests for '{challenge.title}'.")
            
        db.session.commit()
        
        return jsonify({
            'status': status,
            'output': output_msg
        })

    # Notes Page Route
    @app.route('/notes')
    @login_required
    def notes():
        notes_list = Note.query.filter_by(user_id=current_user.id).order_by(Note.updated_at.desc()).all()
        return render_template('notes.html', active_page='notes', notes=notes_list)

    # Add Note Route
    @app.route('/add-note', methods=['POST'])
    @login_required
    def add_note():
        title = request.form.get('title').strip()
        category = request.form.get('category', 'General')
        content = request.form.get('content').strip()
        
        new_note = Note(
            user_id=current_user.id,
            title=title,
            category=category,
            content=content
        )
        db.session.add(new_note)
        db.session.commit()
        
        log_activity("Note Created", f"Took a study note: '{title}'.")
        flash('Note created successfully.', 'success')
        return redirect(url_for('notes'))

    # Edit Note Route
    @app.route('/edit-note/<int:note_id>', methods=['POST'])
    @login_required
    def edit_note(note_id):
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first_or_404()
        note.title = request.form.get('title').strip()
        note.category = request.form.get('category')
        note.content = request.form.get('content').strip()
        note.updated_at = datetime.utcnow()
        
        db.session.commit()
        log_activity("Note Modified", f"Updated details on note: '{note.title}'.")
        flash('Note updated successfully.', 'success')
        return redirect(url_for('notes'))

    # Delete Note Route
    @app.route('/delete-note/<int:note_id>', methods=['POST'])
    @login_required
    def delete_note(note_id):
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first_or_404()
        db.session.delete(note)
        db.session.commit()
        
        log_activity("Note Deleted", f"Deleted notebook card: '{note.title}'.")
        flash('Note deleted.', 'info')
        return redirect(url_for('notes'))

    # Mock Interview Route
    class GuestHistoryItem:
        def __init__(self, category, score, total_questions, date_taken):
            self.category = category
            self.score = score
            self.total_questions = total_questions
            self.date_taken = date_taken

    # Mock Interview Route
    @app.route('/mock-interview')
    def mock_interview():
        if current_user.is_authenticated:
            history = MockInterview.query.filter_by(user_id=current_user.id).order_by(MockInterview.date_taken.desc()).all()
        else:
            session_history = session.get('guest_mock_history', [])
            history = []
            for item in session_history:
                dt = datetime.strptime(item['date_taken_str'], '%Y-%m-%d %H:%M:%S')
                history.append(GuestHistoryItem(
                    category=item['category'],
                    score=item['score'],
                    total_questions=item['total_questions'],
                    date_taken=dt
                ))
            history.reverse()
        return render_template('mock_interview.html', active_page='mock', history=history)

    # Save Mock Interview Score (AJAX POST)
    @app.route('/save-mock-interview', methods=['POST'])
    def save_mock_interview():
        data = request.get_json()
        category = data.get('category')
        score = int(data.get('score'))
        total_questions = int(data.get('total_questions'))
        questions_data = data.get('questions_data', None)
        
        if not current_user.is_authenticated:
            if 'guest_mock_history' not in session:
                session['guest_mock_history'] = []
            session['guest_mock_history'].append({
                'category': category,
                'score': score,
                'total_questions': total_questions,
                'date_taken_str': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            })
            session.modified = True
            return jsonify({'status': 'success'})
            
        new_interview = MockInterview(
            user_id=current_user.id,
            category=category,
            score=score,
            total_questions=total_questions,
            questions_data=questions_data
        )
        db.session.add(new_interview)
        db.session.commit()
        
        pct = round(score / total_questions * 100) if total_questions > 0 else 0
        log_activity("Mock Interview Done", f"Scored {score}/{total_questions} ({pct}%) in {category} timed mock.")
        
        return jsonify({'status': 'success'})

    # Analytics Dashboard Route
    @app.route('/analytics')
    def analytics():
        if not current_user.is_authenticated:
            # Guest user: check if they completed the diagnostic trial in session
            trial_score = session.get('trial_score')
            if trial_score is not None:
                readiness_score = trial_score
                challenges_solved = 0
                total_study_hours = 2.0
                
                # Distribute readiness by categories based on trial score
                if trial_score <= 40:
                    topics_data = [
                        {'name': 'Python Fundamentals', 'readiness': 40},
                        {'name': 'Advanced Python & DB', 'readiness': 20},
                        {'name': 'Full Stack Development', 'readiness': 10},
                        {'name': 'Interview Preparation', 'readiness': 0}
                    ]
                elif trial_score <= 80:
                    topics_data = [
                        {'name': 'Python Fundamentals', 'readiness': 80},
                        {'name': 'Advanced Python & DB', 'readiness': 60},
                        {'name': 'Full Stack Development', 'readiness': 40},
                        {'name': 'Interview Preparation', 'readiness': 20}
                    ]
                else:
                    topics_data = [
                        {'name': 'Python Fundamentals', 'readiness': 100},
                        {'name': 'Advanced Python & DB', 'readiness': 90},
                        {'name': 'Full Stack Development', 'readiness': 75},
                        {'name': 'Interview Preparation', 'readiness': 50}
                    ]
                    
                task_stats = {
                    'completed': 1,
                    'pending': 29,
                    'pct': 3,
                    'completed_hours': 2.0,
                    'remaining_hours': 58.0
                }
                study_hours_pct = 3
                completion_pct = 3
                notes_pct = 0
                exam_pct = trial_score
            else:
                # New guest visitor: show premium demo analytics data
                readiness_score = 75
                challenges_solved = 12
                total_study_hours = 18.0
                task_stats = {
                    'completed': 13,
                    'pending': 17,
                    'pct': 43,
                    'completed_hours': 18.0,
                    'remaining_hours': 42.0
                }
                topics_data = [
                    {'name': 'Python Fundamentals', 'readiness': 90},
                    {'name': 'Advanced Python & DB', 'readiness': 75},
                    {'name': 'Full Stack Development', 'readiness': 50},
                    {'name': 'Interview Preparation', 'readiness': 30}
                ]
                study_hours_pct = 30
                completion_pct = 43
                notes_pct = 60
                exam_pct = 75
                
            daily_study_data = []
            weekly_study_data = []
            setup_completed = True
            
            return render_template('analytics.html',
                                   active_page='analytics',
                                   readiness_score=readiness_score,
                                   total_study_hours=total_study_hours,
                                   challenges_solved=challenges_solved,
                                   task_stats=task_stats,
                                   daily_study_data=daily_study_data,
                                   weekly_study_data=weekly_study_data,
                                   topics_data=topics_data,
                                   setup_completed=setup_completed,
                                   study_hours_pct=study_hours_pct,
                                   completion_pct=completion_pct,
                                   notes_pct=notes_pct,
                                   exam_pct=exam_pct)
                                   
        # Authenticated user
        readiness_score = calculate_readiness(current_user)
        setup_completed = current_user.setup_completed
        
        challenges_solved = ChallengeSubmission.query.filter_by(user_id=current_user.id, status='Solved').distinct(ChallengeSubmission.challenge_id).count()
        
        # Task counters
        total_tasks = Task.query.filter_by(user_id=current_user.id).count()
        completed_tasks = Task.query.filter_by(user_id=current_user.id, is_completed=True).count()
        
        # Calculate overall study hours progress
        completed_plans = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=True).all()
        total_completed_hours = sum(p.hours_allocated for p in completed_plans)
        all_plans = StudyPlan.query.filter_by(user_id=current_user.id).all()
        total_allocated_hours = sum(p.hours_allocated for p in all_plans)
        
        if not total_allocated_hours:
            total_allocated_hours = 60.0  # default fallback
            
        remaining_study_hours = max(0.0, total_allocated_hours - total_completed_hours)
        
        task_stats = {
            'completed': completed_tasks,
            'pending': max(0, total_tasks - completed_tasks),
            'pct': round(completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            'completed_hours': total_completed_hours,
            'remaining_hours': remaining_study_hours
        }
        
        total_study_hours = total_completed_hours
        
        # Calculate percentage metrics
        study_hours_pct = round((total_completed_hours / total_allocated_hours) * 100)
        completion_pct = task_stats['pct']
        
        # Notes taken percentage (target = 10 notes)
        total_notes = Note.query.filter_by(user_id=current_user.id).count()
        notes_pct = min(100, round((total_notes / 10) * 100))
        
        # Exam scores percentage (average of mock interviews)
        mock_interviews = MockInterview.query.filter_by(user_id=current_user.id).all()
        if mock_interviews:
            exam_pct = round(sum((mi.score / mi.total_questions) * 100 for mi in mock_interviews) / len(mock_interviews))
        else:
            exam_pct = 0
            
        # 1. Daily Study hours: past 7 days
        daily_study_data = []
        today = date.today()
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            # Fetch study hour sum from Analytics or StudyPlan completes
            hr_logged = 0.0
            # Check Analytics table first
            an_entry = Analytics.query.filter_by(user_id=current_user.id, date=d).first()
            if an_entry:
                hr_logged = an_entry.study_hours_logged
            else:
                # Summarize completed StudyPlans for this date
                completed_on_d = StudyPlan.query.filter_by(user_id=current_user.id, date=d, is_completed=True).all()
                hr_logged = sum(p.hours_allocated for p in completed_on_d)
                
            daily_study_data.append({
                'date': d.strftime('%d %b'),
                'hours': hr_logged
            })
            
        # 2. Weekly Study hours: past 4 weeks
        weekly_study_data = []
        for w in [1, 2, 3, 4]:
            w_plans = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w, is_completed=True).all()
            w_hours = sum(p.hours_allocated for p in w_plans)
            weekly_study_data.append({
                'week': f'Week {w}',
                'hours': w_hours
            })
            
        # 3. Topic readiness category completion percentages
        topics_data = []
        topic_categories = {
            'Python Fundamentals': 1,
            'Advanced Python & DB': 2,
            'Full Stack Development': 3,
            'Interview Preparation': 4
        }
        for name, w_num in topic_categories.items():
            tot = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w_num).count()
            comp = StudyPlan.query.filter_by(user_id=current_user.id, week_number=w_num, is_completed=True).count()
            readiness_pct = round(comp / tot * 100) if tot > 0 else 0
            topics_data.append({
                'name': name,
                'readiness': readiness_pct
            })
            
        return render_template('analytics.html',
                               active_page='analytics',
                               readiness_score=readiness_score,
                               total_study_hours=total_study_hours,
                               challenges_solved=challenges_solved,
                               task_stats=task_stats,
                               daily_study_data=daily_study_data,
                               weekly_study_data=weekly_study_data,
                               topics_data=topics_data,
                               setup_completed=setup_completed,
                               study_hours_pct=study_hours_pct,
                               completion_pct=completion_pct,
                               notes_pct=notes_pct,
                               exam_pct=exam_pct)

    # Reports Page Route
    @app.route('/reports')
    @login_required
    def reports_page():
        reports = Report.query.filter_by(user_id=current_user.id).order_by(Report.created_at.desc()).all()
        return render_template('reports.html', active_page='reports', reports=reports)

    # Generate PDF/Excel Report Action
    @app.route('/generate-report/<format_type>', methods=['POST'])
    @login_required
    def generate_report_route(format_type):
        if format_type not in ['pdf', 'excel']:
            flash('Invalid report format requested.', 'danger')
            return redirect(url_for('reports_page'))
            
        # Fetch DB records
        plans = StudyPlan.query.filter_by(user_id=current_user.id).all()
        tasks = Task.query.filter_by(user_id=current_user.id).all()
        interviews = MockInterview.query.filter_by(user_id=current_user.id).all()
        readiness_score = calculate_readiness(current_user)
        
        # Save filepath
        filename = f"report_{uuid.uuid4().hex[:8]}_{date.today().strftime('%Y%m%d')}.{format_type}"
        file_path = os.path.join('static', 'reports_downloads', filename)
        
        success = False
        report_name = f"Prep Report ({date.today().strftime('%b %d, %Y')})"
        
        if format_type == 'pdf':
            success = generate_pdf_report(current_user, plans, tasks, interviews, readiness_score, file_path)
            report_name = f"PDF Readiness Report ({date.today().strftime('%b %d')})"
        else:
            success = generate_excel_report(plans, tasks, interviews, file_path)
            report_name = f"Excel Study Schedule ({date.today().strftime('%b %d')})"
            
        if success:
            new_report = Report(
                user_id=current_user.id,
                report_name=report_name,
                report_type=format_type.upper(),
                file_path=file_path
            )
            db.session.add(new_report)
            db.session.commit()
            
            log_activity("Report Generated", f"Exported {format_type.upper()} spreadsheet/readiness report.")
            flash(f'{format_type.upper()} report generated successfully.', 'success')
        else:
            flash(f'Failed to generate {format_type.upper()} report.', 'danger')
            
        return redirect(url_for('reports_page'))

    # Download Report Route
    @app.route('/download-report/<int:report_id>')
    @login_required
    def download_report(report_id):
        report = Report.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
        if os.path.exists(report.file_path):
            return send_file(report.file_path, as_attachment=True)
        else:
            flash('Physical report file not found on server disk.', 'danger')
            return redirect(url_for('reports_page'))

    # Download Certificate of Completion Route
    @app.route('/download-certificate')
    @login_required
    def download_certificate():
        # First calculate roadmap completion rate
        total_days = StudyPlan.query.filter_by(user_id=current_user.id).count()
        completed_days = StudyPlan.query.filter_by(user_id=current_user.id, is_completed=True).count()
        roadmap_percent = round(completed_days / total_days * 100) if total_days > 0 else 0
        
        # Enforce 100% completion constraint
        if roadmap_percent < 100:
            flash('Your roadmap is not fully completed yet. Reach 100% completion to unlock your certificate.', 'warning')
            return redirect(url_for('dashboard'))
            
        # Create output filepath
        os.makedirs(os.path.join('static', 'reports_downloads'), exist_ok=True)
        filename = f"certificate_{current_user.username}_{date.today().strftime('%Y%m%d')}.pdf"
        file_path = os.path.join('static', 'reports_downloads', filename)
        
        success = generate_completion_certificate(current_user, date.today().strftime('%B %d, %Y'), file_path)
        
        if success and os.path.exists(file_path):
            log_activity("Certificate Downloaded", "Downloaded candidate certificate of completion.")
            return send_file(file_path, as_attachment=True)
        else:
            flash('Failed to generate completion certificate.', 'danger')
            return redirect(url_for('dashboard'))

    # Delete Report Route
    @app.route('/delete-report/<int:report_id>', methods=['POST'])
    @login_required
    def delete_report(report_id):
        report = Report.query.filter_by(id=report_id, user_id=current_user.id).first_or_404()
        
        # Remove physical file if it exists
        if os.path.exists(report.file_path):
            try:
                os.remove(report.file_path)
            except Exception as e:
                print(f"Failed to delete file from disk: {e}")
                
        db.session.delete(report)
        db.session.commit()
        
        log_activity("Report Deleted", "Cleared an export file from log history.")
        flash('Report removed from list history.', 'info')
        return redirect(url_for('reports_page'))

    # Profile Page Route
    @app.route('/profile')
    @login_required
    def profile():
        return render_template('profile.html', active_page='profile')

    # Update Profile Details
    @app.route('/update-profile-details', methods=['POST'])
    @login_required
    def update_profile_details():
        username = request.form.get('username').strip()
        email = request.form.get('email').strip()
        preferred_study_time = request.form.get('preferred_study_time', '09:00 AM - 11:00 AM').strip()
        
        # Check unique constraints
        exist_user = User.query.filter(User.id != current_user.id, User.username == username).first()
        if exist_user:
            flash('Username is already taken by another account.', 'danger')
            return redirect(url_for('profile'))
            
        exist_email = User.query.filter(User.id != current_user.id, User.email == email).first()
        if exist_email:
            flash('Email is already taken by another account.', 'danger')
            return redirect(url_for('profile'))
            
        current_user.username = username
        current_user.email = email
        current_user.preferred_study_time = preferred_study_time
        db.session.commit()
        
        log_activity("Profile Modified", "Modified basic account credentials.")
        flash('Profile details updated.', 'success')
        return redirect(url_for('profile'))

    # Update Password Route
    @app.route('/update-password', methods=['POST'])
    @login_required
    def update_password():
        current_pwd = request.form.get('current_password')
        new_pwd = request.form.get('new_password')
        confirm_pwd = request.form.get('confirm_password')
        
        if not current_user.check_password(current_pwd):
            flash('Current password verification failed.', 'danger')
            return redirect(url_for('profile'))
            
        if new_pwd != confirm_pwd:
            flash('New password inputs do not match.', 'danger')
            return redirect(url_for('profile'))
            
        current_user.set_password(new_pwd)
        db.session.commit()
        
        log_activity("Password Changed", "Updated secure password credentials.")
        flash('Password updated successfully.', 'success')
        return redirect(url_for('profile'))

    # Update Password Recovery Security Question
    @app.route('/update-security', methods=['POST'])
    @login_required
    def update_security():
        question = request.form.get('security_question')
        answer = request.form.get('security_answer')
        
        current_user.security_question = question
        if answer and answer.strip():
            current_user.set_security_answer(answer)
            
        db.session.commit()
        log_activity("Security Question Changed", "Updated recovery validation question.")
        flash('Password recovery details updated.', 'success')
        return redirect(url_for('profile'))

    # Update Profile Picture Avatar
    @app.route('/update-profile-pic', methods=['POST'])
    @login_required
    def update_profile_pic():
        if 'profile_pic' not in request.files:
            flash('No file detected in request upload.', 'danger')
            return redirect(url_for('profile'))
            
        file = request.files['profile_pic']
        if file.filename == '':
            flash('No image selected for upload.', 'danger')
            return redirect(url_for('profile'))
            
        if file:
            filename = secure_filename(file.filename)
            # Create unique identifier filename prefix
            ext = os.path.splitext(filename)[1].lower()
            if ext not in ['.png', '.jpg', '.jpeg', '.gif']:
                flash('Only PNG, JPG, JPEG, and GIF images are permitted.', 'danger')
                return redirect(url_for('profile'))
                
            unique_name = f"user_{current_user.id}_{uuid.uuid4().hex[:6]}{ext}"
            file_path = os.path.join('static', 'profile_pics', unique_name)
            
            # Save image file
            file.save(file_path)
            
            # Update user profile picture field in database
            current_user.profile_pic = unique_name
            db.session.commit()
            
            log_activity("Avatar Updated", "Uploaded and set new profile avatar photo.")
            flash('Profile image uploaded successfully.', 'success')
            
        return redirect(url_for('profile'))

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='127.0.0.1', port=5000)

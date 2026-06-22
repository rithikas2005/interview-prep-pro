import json
from datetime import datetime, timedelta

def get_topics_config(experience_level, skill_level):
    """
    Returns a configured set of 30 days of templates based on experience and skill level.
    """
    is_experienced = (experience_level == 'Experienced')
    is_beginner = (skill_level == 'Beginner')
    is_advanced = (skill_level == 'Advanced')
    
    # Base structure
    topics = []
    
    # WEEK 1: Python Fundamentals (Days 1-7)
    w1_topics = [
        {
            "day": 1, "week": 1,
            "topic": "Variables & Data Types",
            "desc": "Understand Python variables, memory allocation, and basic types (int, float, complex). Learn standard naming conventions (PEP 8)." if not is_advanced else "Deep dive into Python variables, dynamic typing, namespaces (LEGB rule), object reference, and mutability vs immutability.",
            "resources": [
                {"name": "W3Schools Python Variables", "link": "https://www.w3schools.com/python/python_variables.asp"},
                {"name": "Real Python: Variables in Python", "link": "https://realpython.com/python-variables/"}
            ]
        },
        {
            "day": 2, "week": 1,
            "topic": "Operators & Expressions",
            "desc": "Learn arithmetic, assignment, comparison, logical, identity, and membership operators in Python. Understand operator precedence." if not is_advanced else "Explore operator overloading, bitwise operations, evaluation orders, and short-circuit logic behavior in Python.",
            "resources": [
                {"name": "GeeksforGeeks: Python Operators", "link": "https://www.geeksforgeeks.org/python-operators/"},
                {"name": "Programiz: Python Operators", "link": "https://www.programiz.com/python-programming/operators"}
            ]
        },
        {
            "day": 3, "week": 1,
            "topic": "Conditional Logic",
            "desc": "Master if, elif, else statements. Learn how to write clean nested conditions and use short-hand ternary operators." if not is_advanced else "Analyze conditional optimization, structural pattern matching (match-case introduced in Python 3.10), and truthy/falsy internals.",
            "resources": [
                {"name": "Real Python: Conditional Statements", "link": "https://realpython.com/python-conditional-statements/"},
                {"name": "W3Schools Python If Else", "link": "https://www.w3schools.com/python/python_conditions.asp"}
            ]
        },
        {
            "day": 4, "week": 1,
            "topic": "Loops & Control Flow",
            "desc": "Learn for and while loops, list iterations, range() function, and loop control statements like break, continue, and pass." if not is_advanced else "Understand loop performance, the else clause in loops, generator expressions in loops, and avoiding nested loops using itertools.",
            "resources": [
                {"name": "GeeksforGeeks: Loops in Python", "link": "https://www.geeksforgeeks.org/loops-in-python/"},
                {"name": "Real Python: Python 'while' Loops", "link": "https://realpython.com/python-while-loop/"}
            ]
        },
        {
            "day": 5, "week": 1,
            "topic": "Functions & Variable Scope",
            "desc": "Understand function definitions, arguments (*args, **kwargs), return values, and local vs global variable scopes." if not is_advanced else "Deep dive into First-Class Functions, closures, lambda expressions, decorators, and function annotations/type hinting.",
            "resources": [
                {"name": "Real Python: Defining Functions", "link": "https://realpython.com/defining-your-own-python-function/"},
                {"name": "W3Schools Python Functions", "link": "https://www.w3schools.com/python/python_functions.asp"}
            ]
        },
        {
            "day": 6, "week": 1,
            "topic": "String Manipulations",
            "desc": "Learn string indexing, slicing, concatenation, formatting (f-strings), and common string helper methods (strip, split, join)." if not is_advanced else "Study string formatting performance, regular expressions (re module), string encodings (Unicode/UTF-8), and string internalization/immutability internals.",
            "resources": [
                {"name": "W3Schools Python Strings", "link": "https://www.w3schools.com/python/python_strings.asp"},
                {"name": "Real Python: Python Strings", "link": "https://realpython.com/python-strings/"}
            ]
        },
        {
            "day": 7, "week": 1,
            "topic": "Lists, Tuples & Dicts",
            "desc": "Master Python collections: Lists (mutable, indexable), Tuples (immutable), and Dictionaries (key-value pairs). Learn common methods." if not is_advanced else "Deep dive into time complexity of list/tuple/dict operations, hash table collisions in dicts, list comprehensions, and memory usage comparison.",
            "resources": [
                {"name": "Real Python: Lists and Tuples", "link": "https://realpython.com/python-lists-tuples/"},
                {"name": "W3Schools Python Dictionaries", "link": "https://www.w3schools.com/python/python_dictionaries.asp"}
            ]
        }
    ]
    topics.extend(w1_topics)

    # WEEK 2: Advanced Python + Database (Days 8-15)
    w2_topics = [
        {
            "day": 8, "week": 2,
            "topic": "OOP Concepts: Classes & Objects",
            "desc": "Understand class creation, object instantiation, attributes, constructors (__init__), and self reference." if not is_advanced else "Study the Python object model, custom __new__ vs __init__ constructors, and meta-programming/metaclasses.",
            "resources": [
                {"name": "W3Schools Python Classes", "link": "https://www.w3schools.com/python/python_classes.asp"},
                {"name": "Real Python: OOP in Python", "link": "https://realpython.com/python3-object-oriented-programming/"}
            ]
        },
        {
            "day": 9, "week": 2,
            "topic": "OOP: Inheritance & Polymorphism",
            "desc": "Learn single/multiple inheritance, method overriding, super() function, and basic encapsulation using private variables." if not is_advanced else "Deep dive into Multiple Inheritance, Method Resolution Order (MRO), C3 Linearization, Abstract Base Classes (ABCs), and interface design.",
            "resources": [
                {"name": "GeeksforGeeks: Inheritance in Python", "link": "https://www.geeksforgeeks.org/inheritance-in-python/"},
                {"name": "Real Python: Inheritance and Composition", "link": "https://realpython.com/inheritance-composition-python/"}
            ]
        },
        {
            "day": 10, "week": 2,
            "topic": "Exception Handling",
            "desc": "Learn how to use try, except, else, finally blocks. Raise custom exceptions and handle built-in error types." if not is_advanced else "Study exception propagation, traceback objects, custom context managers (enter/exit), and writing robust exceptionhierarchies.",
            "resources": [
                {"name": "W3Schools Python Try Except", "link": "https://www.w3schools.com/python/python_try_except.asp"},
                {"name": "Real Python: Exception Handling", "link": "https://realpython.com/python-exceptions/"}
            ]
        },
        {
            "day": 11, "week": 2,
            "topic": "File Handling & Context Managers",
            "desc": "Learn how to open, read, write, and close text and CSV files. Master the use of 'with' statements (context managers)." if not is_advanced else "Understand binary file manipulation, buffer streams, serialization/deserialization (pickle/json), and building custom context managers.",
            "resources": [
                {"name": "W3Schools Python File Handling", "link": "https://www.w3schools.com/python/python_file_handling.asp"},
                {"name": "GeeksforGeeks: File Handling", "link": "https://www.geeksforgeeks.org/file-handling-in-python/"}
            ]
        },
        {
            "day": 12, "week": 2,
            "topic": "Modules & Packages",
            "desc": "Understand python modules, importing built-in modules (os, sys, math, datetime), and building custom modules/packages." if not is_advanced else "Study relative vs absolute imports, sys.path modification, import locks, packaging tools (setuptools/pip), and virtual environment architecture.",
            "resources": [
                {"name": "W3Schools Python Modules", "link": "https://www.w3schools.com/python/python_modules.asp"},
                {"name": "Real Python: Modules and Packages", "link": "https://realpython.com/python-modules-packages/"}
            ]
        },
        {
            "day": 13, "week": 2,
            "topic": "SQL Basics & CRUD Operations",
            "desc": "Introduction to Databases. Learn basic SQL queries: SELECT, INSERT, UPDATE, DELETE, and WHERE clause filters." if not is_advanced else "Study advanced queries: subqueries, aggregation, GROUP BY, HAVING, transaction isolation levels (ACID), and SQL injection prevention.",
            "resources": [
                {"name": "W3Schools SQL Tutorial", "link": "https://www.w3schools.com/sql/"},
                {"name": "SQLBolt - Learn SQL", "link": "https://sqlbolt.com/"}
            ]
        },
        {
            "day": 14, "week": 2,
            "topic": "SQL Joins",
            "desc": "Learn the different types of table joins: INNER JOIN, LEFT JOIN, RIGHT JOIN, and FULL JOIN. Practice writing multi-table queries." if not is_advanced else "Understand database indexing relative to joins, self joins, cross joins, optimizing join performance, and execution plans.",
            "resources": [
                {"name": "W3Schools SQL Joins", "link": "https://www.w3schools.com/sql/sql_join.asp"},
                {"name": "GeeksforGeeks: SQL Joins", "link": "https://www.geeksforgeeks.org/sql-join-set-1-inner-left-right-and-full-joins/"}
            ]
        },
        {
            "day": 15, "week": 2,
            "topic": "Normalization & Stored Procedures",
            "desc": "Understand database normalization rules (1NF, 2NF, 3NF), primary/foreign keys, and basic database indexing concepts." if not is_advanced else "Deep dive into database normalization vs denormalization for read/write optimization, database triggers, views, stored procedures, and query planners.",
            "resources": [
                {"name": "GeeksforGeeks: Normalization in DBMS", "link": "https://www.geeksforgeeks.org/dbms-normalization-1nf-2nf-3nf-bcnf/"},
                {"name": "SQL Tutorial - Indexes", "link": "https://www.sqltutorial.org/sql-indexes/"}
            ]
        }
    ]
    topics.extend(w2_topics)

    # WEEK 3: Full Stack Development (Days 16-23)
    w3_topics = [
        {
            "day": 16, "week": 3,
            "topic": "HTML Basics & Structure",
            "desc": "Learn core HTML elements, tags, attributes, semantic layout (header, footer, nav, section), and creating forms." if not is_advanced else "Understand SEO optimization using meta tags, HTML5 semantics, accessibility standards (ARIA), and form validation API.",
            "resources": [
                {"name": "W3Schools HTML Tutorial", "link": "https://www.w3schools.com/html/"},
                {"name": "MDN Web Docs: HTML Basics", "link": "https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/HTML_basics"}
            ]
        },
        {
            "day": 17, "week": 3,
            "topic": "CSS Styling & Layouts",
            "desc": "Learn CSS selectors, colors, fonts, margins, padding, box model, and layout models (Flexbox, Grid)." if not is_advanced else "Study CSS custom properties (variables), media queries for responsive design, grid/flex performance, transitions, animations, and CSS reset models.",
            "resources": [
                {"name": "W3Schools CSS Tutorial", "link": "https://www.w3schools.com/css/"},
                {"name": "MDN Web Docs: CSS Layouts", "link": "https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout/Introduction"}
            ]
        },
        {
            "day": 18, "week": 3,
            "topic": "JavaScript Fundamentals",
            "desc": "Learn variables, loops, conditional statements, basic DOM manipulation, and dynamic event listeners (clicks, inputs) in JavaScript." if not is_advanced else "Explore advanced JS: closures, event delegation, Promises, Async/Await, Fetch API, ES6 modules, and event loop architecture.",
            "resources": [
                {"name": "W3Schools JavaScript Tutorial", "link": "https://www.w3schools.com/js/"},
                {"name": "MDN JavaScript Guide", "link": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"}
            ]
        },
        {
            "day": 19, "week": 3,
            "topic": "Bootstrap 5 CSS Framework",
            "desc": "Learn the Bootstrap Grid system (row, col-md-*), navigation components, forms styling, card styles, and alert alerts." if not is_advanced else "Optimize Bootstrap: compiling custom Sass, utility-first styling overrides, responsive utility classes, and integrating Bootstrap interactive JS plugins.",
            "resources": [
                {"name": "Bootstrap 5 Docs", "link": "https://getbootstrap.com/docs/5.3/getting-started/introduction/"},
                {"name": "W3Schools Bootstrap 5 Tutorial", "link": "https://www.w3schools.com/bootstrap5/"}
            ]
        },
        {
            "day": 20, "week": 3,
            "topic": "Flask Web Framework: Introduction",
            "desc": "Build your first Flask app. Understand app routing (@app.route), returning HTML, rendering Jinja2 templates, and static asset mapping." if not is_advanced else "Study Flask application context, request context, blueprints for modular apps, and configuration hierarchies.",
            "resources": [
                {"name": "Flask Quickstart", "link": "https://flask.palletsprojects.com/en/3.0.x/quickstart/"},
                {"name": "Real Python: Flask Tutorial", "link": "https://realpython.com/flask-by-example-part-1-project-setup/"}
            ]
        },
        {
            "day": 21, "week": 3,
            "topic": "REST APIs & Request Methods",
            "desc": "Understand GET, POST, PUT, DELETE requests, handling URL parameters, processing form data, and returning JSON responses in Flask." if not is_advanced else "Implement RESTful design principles, custom API error handlers, serialization, and API versioning schemas.",
            "resources": [
                {"name": "Flask Docs: Requests & APIs", "link": "https://flask.palletsprojects.com/en/3.0.x/quickstart/#about-responses"},
                {"name": "REST API Tutorial", "link": "https://restfulapi.net/"}
            ]
        },
        {
            "day": 22, "week": 3,
            "topic": "Database Integration & CRUD in Flask",
            "desc": "Connect your Flask app to a database using Flask-SQLAlchemy. Create models, and implement database Create, Read, Update, Delete (CRUD) actions." if not is_advanced else "Optimize DB integration: using transaction context managers, database migrations (Flask-Migrate), query profiling, and handling N+1 query problems.",
            "resources": [
                {"name": "Flask-SQLAlchemy Docs", "link": "https://flask-sqlalchemy.palletsprojects.com/"},
                {"name": "Real Python: Flask & SQLAlchemy", "link": "https://realpython.com/flask-connexion-sqlalchemy-database/"}
            ]
        },
        {
            "day": 23, "week": 3,
            "topic": "Authentication & Session Management",
            "desc": "Secure your Flask routes. Implement user login, register, password hashing, and session management using Flask-Login." if not is_experienced else "Secure APIs and Web apps: JWT-based authentication, CSRF protection, CORS configuration, Flask-Login remember-me cookie security, and OAuth flows.",
            "resources": [
                {"name": "Flask-Login Docs", "link": "https://flask-login.readthedocs.io/"},
                {"name": "Real Python: Flask Authentication", "link": "https://realpython.com/using-flask-login-for-user-management/"}
            ]
        }
    ]
    topics.extend(w3_topics)

    # WEEK 4: Interview Preparation (Days 24-30)
    w4_topics = [
        {
            "day": 24, "week": 4,
            "topic": "Data Structures & Algorithms (Part 1)",
            "desc": "Learn lists/arrays, stacks, queues, linked lists, and basic search algorithms (Linear Search, Binary Search) with time complexities." if not is_advanced else "Master hash maps, trees (BST, AVL), heaps, graph traversals (DFS/BFS), and dynamic programming paradigms (greedy algorithms).",
            "resources": [
                {"name": "GeeksforGeeks: Data Structures", "link": "https://www.geeksforgeeks.org/data-structures/"},
                {"name": "LeetCode - Study DSA", "link": "https://leetcode.com/"}
            ]
        },
        {
            "day": 25, "week": 4,
            "topic": "Data Structures & Algorithms (Part 2)",
            "desc": "Learn sorting algorithms (Bubble Sort, Merge Sort, Quick Sort), bubble/insertion mechanics, and recursion basics." if not is_advanced else "Study algorithmic optimizations, tree balancing, sliding window techniques, recursive backtracking, and advanced complexity analysis (Big O).",
            "resources": [
                {"name": "GeeksforGeeks: Analysis of Algorithms", "link": "https://www.geeksforgeeks.org/analysis-of-algorithms-set-1-asymptotic-analysis/"},
                {"name": "Visualgo - Visualizing Algorithms", "link": "https://visualgo.net/"}
            ]
        },
        {
            "day": 26, "week": 4,
            "topic": "Core Technical Questions",
            "desc": "Prepare answers for standard Python & Full Stack technical questions (e.g. difference between list and tuple, SQL joins, HTTP methods)." if not is_experienced else "Prepare for high-level technical questions: system design, cache invalidation, database sharding, microservices architecture, and load balancing.",
            "resources": [
                {"name": "Full Stack Developer Interview Questions", "link": "https://www.interviewbit.com/full-stack-developer-interview-questions/"},
                {"name": "Python Interview Questions", "link": "https://www.geeksforgeeks.org/python-interview-questions/"}
            ]
        },
        {
            "day": 27, "week": 4,
            "topic": "HR Questions & Behavioral Prep",
            "desc": "Master behavioral interview questions. Outline your answers using the STAR method (Situation, Task, Action, Result) for questions like 'Tell me about yourself'." if not is_experienced else "Practice management-style behavioral questions: resolving team conflicts, explaining technical debt to stakeholders, and explaining architectural failures.",
            "resources": [
                {"name": "The STAR Method for Interviews", "link": "https://www.themuse.com/advice/star-method-behavioral-job-interview-questions"},
                {"name": "Top HR Interview Questions", "link": "https://www.geeksforgeeks.org/top-hr-interview-questions-and-answers/"}
            ]
        },
        {
            "day": 28, "week": 4,
            "topic": "Resume Review & GitHub Showcase",
            "desc": "Optimize your resume. Highlight key projects, technical skills (Python, Flask, MySQL), and format your resume for Applicant Tracking Systems (ATS)." if not is_experienced else "Polish your resume for senior roles: emphasize business impact, cost reductions, system scale metrics (QPS, throughput), and architectural ownership.",
            "resources": [
                {"name": "ATS Resume Builder Guidelines", "link": "https://www.jobscan.co/blog/ats-friendly-resume-format/"},
                {"name": "GitHub Profile Readme Builder", "link": "https://github.com/abhisheknaiidu/awesome-github-profile-readme"}
            ]
        },
        {
            "day": 29, "week": 4,
            "topic": "Mock Interview Practice",
            "desc": "Perform an interactive mock interview. Answer technical, coding, and HR questions under a simulated timer. Assess your readiness score.",
            "resources": [
                {"name": "Pramp - Free Peer Mock Interviews", "link": "https://www.pramp.com/"},
                {"name": "Interviewing.io - Anonymous Mock Interviews", "link": "https://interviewing.io/"}
            ]
        },
        {
            "day": 30, "week": 4,
            "topic": "Final Revision & Strategy",
            "desc": "Review key definitions, study notes, cheat sheets. Confirm interview details and plan your introduction.",
            "resources": [
                {"name": "Python Cheat Sheet", "link": "https://www.pythoncheatsheet.org/"},
                {"name": "Full Stack Developer Cheat Sheet", "link": "https://devhints.io/"}
            ]
        }
    ]
    topics.extend(w4_topics)
    
    return topics

def generate_roadmap(user_id, start_date, interview_date_str, experience_level, daily_hours, skill_level):
    """
    Generates a list of StudyPlan objects.
    """
    # Parse date
    interview_date = datetime.strptime(interview_date_str, "%Y-%m-%d").date()
    
    # Generate 30 days starting from start_date
    plans = []
    topics_config = get_topics_config(experience_level, skill_level)
    
    # We distribute the 30 tasks day-by-day.
    # The actual date of Day X will be start_date + (X - 1) days
    # We prefix each topic with its syllabus track category to show progression.
    week_tracks = {
        1: "Python Basics",
        2: "Advanced Python",
        3: "Full Stack MVC (Project Level)",
        4: "Interview Prep & System Design"
    }
    
    for item in topics_config:
        day_num = item["day"]
        week_num = item["week"]
        plan_date = start_date + timedelta(days=day_num - 1)
        
        track_prefix = week_tracks.get(week_num, "Prep")
        full_topic = f"{track_prefix}: {item['topic']}"
        
        plans.append({
            "user_id": user_id,
            "day_number": day_num,
            "week_number": week_num,
            "date": plan_date,
            "topic": full_topic,
            "description": item["desc"],
            "hours_allocated": float(daily_hours),
            "resources": json.dumps(item["resources"]),
            "is_completed": False
        })
        
    return plans

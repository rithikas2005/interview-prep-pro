import os
import json
from models import db, CodingChallenge
from app import create_app

def init_database():
    # 1. Create static assets folders if they don't exist
    os.makedirs(os.path.join('static', 'profile_pics'), exist_ok=True)
    os.makedirs(os.path.join('static', 'reports_downloads'), exist_ok=True)
    
    # 2. Write a valid 1x1 pixel transparent PNG file as default.png
    default_avatar_path = os.path.join('static', 'profile_pics', 'default.png')
    if not os.path.exists(default_avatar_path):
        png_bytes = (
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\rIDATx\x9cc`\x00\x01\x00'
            b'\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        with open(default_avatar_path, 'wb') as f:
            f.write(png_bytes)
        print("Created default avatar placeholder default.png")

    # 2.5 Ensure the database exists if using MySQL
    db_user = os.environ.get('DB_USER', None)
    db_password = os.environ.get('DB_PASSWORD', None)
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_name = os.environ.get('DB_NAME', 'interview_prep_db')
    
    if db_user is not None and db_password is not None:
        try:
            import pymysql
            print(f"Connecting to MySQL server at {db_host} to ensure '{db_name}' database exists...")
            connection = pymysql.connect(
                host=db_host,
                user=db_user,
                password=db_password,
                port=3306,
                connect_timeout=5
            )
            with connection.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
                print(f"Database '{db_name}' verified/created.")
            connection.close()
        except Exception as e:
            print(f"Warning: Could not auto-create database '{db_name}' via MySQL connection: {e}")
            print("Proceeding to let SQLAlchemy handle connection...")

    # 3. Create Flask Application Context to init SQLAlchemy
    app = create_app()
    with app.app_context():
        # Create tables
        db.create_all()
        print("Database tables initialized successfully.")
        
        # Check if already seeded
        if CodingChallenge.query.count() > 0:
            print("Coding challenges already seeded.")
            return
            
        # 4. Seed Coding Challenges
        challenges = [
            CodingChallenge(
                title="Reverse String",
                category="Python",
                difficulty="Easy",
                description="Write a function reverse_string(s) that takes a string s and returns it reversed.",
                code_template="def reverse_string(s):\n    # Write your code here\n    return s",
                test_cases=json.dumps([
                    {"input": "'hello'", "expected": "'olleh'"},
                    {"input": "'world'", "expected": "'dlrow'"},
                    {"input": "''", "expected": "''"}
                ]),
                solution="def reverse_string(s):\n    return s[::-1]"
            ),
            CodingChallenge(
                title="FizzBuzz",
                category="Python",
                difficulty="Easy",
                description="Write a function fizzbuzz(n) that returns a list of strings representing numbers from 1 to n.\nFor multiples of 3, return 'Fizz'. For multiples of 5, return 'Buzz'. For multiples of both, return 'FizzBuzz'. Otherwise, return the number as a string.",
                code_template="def fizzbuzz(n):\n    # Write your code here\n    return []",
                test_cases=json.dumps([
                    {"input": "3", "expected": "['1', '2', 'Fizz']"},
                    {"input": "5", "expected": "['1', '2', 'Fizz', '4', 'Buzz']"},
                    {"input": "15", "expected": "['1', '2', 'Fizz', '4', 'Buzz', 'Fizz', '7', '8', 'Fizz', 'Buzz', '11', 'Fizz', '13', '14', 'FizzBuzz']"}
                ]),
                solution="def fizzbuzz(n):\n    res = []\n    for i in range(1, n+1):\n        if i % 15 == 0:\n            res.append('FizzBuzz')\n        elif i % 3 == 0:\n            res.append('Fizz')\n        elif i % 5 == 0:\n            res.append('Buzz')\n        else:\n            res.append(str(i))\n    return res"
            ),
            CodingChallenge(
                title="Filter Odd Numbers",
                category="Python",
                difficulty="Easy",
                description="Write a function filter_odds(nums) that takes a list of integers nums and returns a new list containing only the odd numbers, using a list comprehension.",
                code_template="def filter_odds(nums):\n    # Write your code here\n    return []",
                test_cases=json.dumps([
                    {"input": "[1, 2, 3, 4, 5]", "expected": "[1, 3, 5]"},
                    {"input": "[2, 4, 6]", "expected": "[]"},
                    {"input": "[]", "expected": "[]"}
                ]),
                solution="def filter_odds(nums):\n    return [x for x in nums if x % 2 != 0]"
            ),
            CodingChallenge(
                title="Valid Parentheses",
                category="DSA",
                difficulty="Medium",
                description="Write a function is_valid_parentheses(s) that takes a string s containing characters '(', ')', '{', '}', '[' and ']' and determines if the input string is valid.\nAn input string is valid if brackets close in the correct order.",
                code_template="def is_valid_parentheses(s):\n    # Write your code here\n    return False",
                test_cases=json.dumps([
                    {"input": "'()[]{}'", "expected": "True"},
                    {"input": "'(]'", "expected": "False"},
                    {"input": "'([)]'", "expected": "False"},
                    {"input": "'{[]}'", "expected": "True"}
                ]),
                solution="def is_valid_parentheses(s):\n    stack = []\n    mapping = {')': '(', '}': '{', ']': '['}\n    for char in s:\n        if char in mapping:\n            top = stack.pop() if stack else '#'\n            if mapping[char] != top:\n                return False\n        else:\n            stack.append(char)\n    return not stack"
            ),
            CodingChallenge(
                title="Two Sum Target",
                category="DSA",
                difficulty="Medium",
                description="Write a function two_sum(params) that takes a tuple params in the format: (nums_list, target_integer).\nIt must return a list of indices of the two numbers that sum up to target.\nAssume exactly one solution exists and return indices sorted.",
                code_template="def two_sum(params):\n    nums, target = params\n    # Write your code here\n    return []",
                test_cases=json.dumps([
                    {"input": "([2, 7, 11, 15], 9)", "expected": "[0, 1]"},
                    {"input": "([3, 2, 4], 6)", "expected": "[1, 2]"},
                    {"input": "([3, 3], 6)", "expected": "[0, 1]"}
                ]),
                solution="def two_sum(params):\n    nums, target = params\n    seen = {}\n    for i, num in enumerate(nums):\n        diff = target - num\n        if diff in seen:\n            return [seen[diff], i]\n        seen[num] = i\n    return []"
            ),
            CodingChallenge(
                title="SQL: Select High Salaries",
                category="SQL",
                difficulty="Easy",
                description="Write a function sql_query() that returns a string representing a SQL query to select all columns from the employees table where salary is strictly greater than 50000.",
                code_template="def sql_query():\n    # Return query string\n    return \"\"",
                test_cases=json.dumps([
                    {"input": "None", "expected": "'SELECT * FROM employees WHERE salary > 50000'"}
                ]),
                solution="def sql_query():\n    return 'SELECT * FROM employees WHERE salary > 50000'"
            ),
            CodingChallenge(
                title="SQL: Inner Join Orders",
                category="SQL",
                difficulty="Medium",
                description="Write a function sql_join_query() that returns a string representing a SQL query to select customers.name and orders.order_id by performing an INNER JOIN on customers and orders tables on customer_id.",
                code_template="def sql_join_query():\n    # Return query string\n    return \"\"",
                test_cases=json.dumps([
                    {"input": "None", "expected": "'SELECT customers.name, orders.order_id FROM customers INNER JOIN orders ON customers.customer_id = orders.customer_id'"}
                ]),
                solution="def sql_join_query():\n    return 'SELECT customers.name, orders.order_id FROM customers INNER JOIN orders ON customers.customer_id = orders.customer_id'"
            )
        ]
        
        for ch in challenges:
            db.session.add(ch)
            
        db.session.commit()
        print("Coding challenges seeded successfully.")

if __name__ == '__main__':
    init_database()

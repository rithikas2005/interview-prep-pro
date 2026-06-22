import os

# Load .env file if it exists
if os.path.exists('.env'):
    with open('.env', 'r', encoding='utf-8') as f:
        for line in f:
            if '=' in line and not line.strip().startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k.strip()] = v.strip()

class Config:
    # Secret key for session signing
    SECRET_KEY = os.environ.get('SECRET_KEY', 'interviewprep-secret-key-1324!#$')
    
    # Database configuration
    DB_USER = os.environ.get('DB_USER', None)
    DB_PASSWORD = os.environ.get('DB_PASSWORD', None)
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_NAME = os.environ.get('DB_NAME', 'interview_prep_db')
    
    # If MySQL credentials are provided, use MySQL. Otherwise, use SQLite.
    if DB_USER is not None and DB_PASSWORD is not None:
        SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    else:
        # Fallback to local SQLite database in the workspace directory
        base_dir = os.path.abspath(os.path.dirname(__file__))
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(base_dir, 'interview_prep.db')}"
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Additional App Configs
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload

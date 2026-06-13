import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'student_complaint_app_secure_secret_key_129837192')
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB limit

    DB_TYPE = 'firebase'  # 'sqlite', 'mysql', or 'firebase'
    
    # SQLite
    SQLITE_DB_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'complaints.db')
    
    # MySQL (Optional - configuration template)
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''
    MYSQL_DB = 'student_complaints'

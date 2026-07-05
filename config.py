import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'siapmasak-secret-key-2024')

    # Flask 3.1 compatibility keys
    SECRET_KEY_FALLBACKS: list = []
    SESSION_COOKIE_PARTITIONED = False

    # MySQL Config
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'siapmasak')
    MYSQL_CURSORCLASS = 'DictCursor'

    # Admin Default Credentials
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

    # Upload folder
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

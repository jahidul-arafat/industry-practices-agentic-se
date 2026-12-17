"""Settings from environment variables (secrets live only in the server's .env file)."""
import os


def _bool(name, default):
    return os.environ.get(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql+psycopg://lms:lms@localhost:5432/lms')
SECRET_KEY = os.environ.get('SECRET_KEY', '')
COOKIE_SECURE = _bool('COOKIE_SECURE', True)
SESSION_HOURS = int(os.environ.get('SESSION_HOURS', '12'))
CONTENT_DIR = os.environ.get('CONTENT_DIR', os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
# graded quizzes come only from this PRIVATE folder (synced from the private assessments repo), never from CONTENT_DIR
ASSESSMENTS_DIR = os.environ.get('ASSESSMENTS_DIR', '/assessments')
UPLOAD_DIR = os.environ.get('UPLOAD_DIR', '/data/uploads')
TIMEZONE = os.environ.get('TIMEZONE', 'Asia/Dhaka')
SITE_URL = os.environ.get('SITE_URL', 'https://agentic-se.62-171-148-12.sslip.io')
COURSE_SITE = 'https://thinking-automata.github.io/industry-practices-agentic-se/'

MAX_FILE_BYTES = int(os.environ.get('MAX_FILE_MB', '10')) * 1024 * 1024
MAX_FILES = 3
ALLOWED_EXT = ('pdf', 'docx', 'pptx', 'xlsx', 'zip', 'png', 'jpg', 'jpeg', 'txt', 'md', 'py', 'js', 'ts', 'java', 'ipynb')

PRACTICE_ATTEMPTS = 5
PRACTICE_SETS = 3
LOGIN_MAX_PER_USER = 5      # failed logins per username per window
LOGIN_MAX_PER_IP = 30       # failed logins per address per window
LOGIN_WINDOW_MIN = 15
SUBMIT_GRACE_MIN = 5        # minutes after a quiz closes (or its time runs out) that a started attempt may still be submitted

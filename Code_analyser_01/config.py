# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Direct variable assignment
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
GITHUB_CLIENT_ID = os.getenv('GITHUB_CLIENT_ID')
GITHUB_CLIENT_SECRET = os.getenv('GITHUB_CLIENT_SECRET')
GITHUB_ACCESS_TOKEN = os.getenv('GITHUB_ACCESS_TOKEN')

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / 'outputs'
TEMP_DIR = BASE_DIR / 'temp'

# FIXED: Create data directory and use proper path
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)  # Create directory if it doesn't exist
DATABASE_PATH = DATA_DIR / 'code_analysis.db'
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

MAX_FILE_SIZE = 100000
SUPPORTED_LANGUAGES = {
    '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
    '.java': 'java', '.go': 'go', '.rs': 'rust', '.cpp': 'cpp',
    '.c': 'c', '.vb': 'vbnet', '.vbp': 'vb6', '.frm': 'vb6',
    '.bas': 'vb6', '.cls': 'vb6', '.ctl': 'vb6'
}

IGNORE_DIRS = ['.git', '__pycache__', '.venv', 'venv', 'node_modules']
IGNORE_FILES = ['package-lock.json', 'yarn.lock', '.DS_Store']
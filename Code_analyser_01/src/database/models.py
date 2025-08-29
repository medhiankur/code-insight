# src/database/models.py
import sqlite3
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List, Any

# Import config directly
try:
    from config import DATABASE_PATH
except ImportError:
    # Fallback: use relative path
    DATABASE_PATH = Path(__file__).parent.parent.parent / 'data' / 'code_analysis.db'

class DatabaseManager:
    def __init__(self):
        # Ensure the data directory exists
        DATABASE_PATH.parent.mkdir(exist_ok=True)
        
        try:
            self.conn = sqlite3.connect(str(DATABASE_PATH))
            self._create_tables()
            print(f"Database connected: {DATABASE_PATH}")
        except Exception as e:
            print(f"Database connection failed: {e}")
            # Fallback to in-memory database
            self.conn = sqlite3.connect(':memory:')
            self._create_tables()
            print("Using in-memory database as fallback")
    
    def _create_tables(self):
        """Create database tables"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo_url TEXT NOT NULL,
            file_path TEXT NOT NULL,
            analysis_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS dependencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo_url TEXT NOT NULL,
            source_file TEXT NOT NULL,
            target_file TEXT NOT NULL,
            dependency_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        self.conn.commit()
    
    def save_analysis(self, analysis_data: Dict[str, Any]):
        """Save analysis results to database"""
        try:
            cursor = self.conn.cursor()
            
            cursor.execute('''
            INSERT INTO analyses (repo_url, file_path, analysis_json)
            VALUES (?, ?, ?)
            ''', (
                analysis_data.get('repo_url', 'unknown'),
                analysis_data['file_path'],
                json.dumps(analysis_data)
            ))
            
            self.conn.commit()
        except Exception as e:
            print(f"Error saving analysis: {e}")
    
    def get_analyses(self, repo_url: str) -> List[Dict[str, Any]]:
        """Get all analyses for a repository"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
            SELECT analysis_json FROM analyses WHERE repo_url = ?
            ''', (repo_url,))
            
            return [json.loads(row[0]) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching analyses: {e}")
            return []
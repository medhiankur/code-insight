# src/analysis/parser.py
import ast
import re
from pathlib import Path
from typing import Dict, List, Any
import config

class CodeParser:
    def __init__(self):
        self.parsers = {}
    
    def find_code_files(self, repo_path) -> List[Path]:
        """Find all code files in repository"""
        # Ensure repo_path is a Path object
        if isinstance(repo_path, str):
            repo_path = Path(repo_path)
        
        code_files = []
        
        for ext in config.SUPPORTED_LANGUAGES.keys():
            # Use rglob on Path object, not string
            code_files.extend(repo_path.rglob(f"*{ext}"))
        
        # Filter out ignored directories and files
        filtered_files = []
        for file_path in code_files:
            if any(part in config.IGNORE_DIRS for part in file_path.parts):
                continue
            if file_path.name in config.IGNORE_FILES:
                continue
            if file_path.stat().st_size > config.MAX_FILE_SIZE:
                continue
            filtered_files.append(file_path)
        
        return filtered_files
    
    def parse_file(self, file_path) -> Dict[str, Any]:
        """Parse a code file and extract structure"""
        # Ensure file_path is a Path object
        if isinstance(file_path, str):
            file_path = Path(file_path)
            
        ext = file_path.suffix.lower()
        language = config.SUPPORTED_LANGUAGES.get(ext)
        
        if not language:
            return {}
        
        # Try different encodings
        content = None
        encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding, errors='replace') as f:
                    content = f.read()
                break  # If successful, break the loop
            except Exception as e:
                continue
        
        if content is None:
            return {
                'error': 'Could not read file with any supported encoding',
                'file_path': str(file_path),
                'type': 'error'
            }
        
        try:
            # Parse the content based on language
            if language == 'python':
                return self._parse_python(content, file_path)
            elif language == 'vb6':
                return self._parse_vb6(content, file_path)
            else:
                return self._parse_generic(content, file_path, language)
        except Exception as e:
            return {
                'error': str(e),
                'file_path': str(file_path),
                'type': 'error'
            }
    
    def _parse_python(self, content: str, file_path: Path) -> Dict[str, Any]:
        """Parse Python file using AST"""
        try:
            tree = ast.parse(content)
            imports = []
            functions = []
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
                elif isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)
            
            return {
                'imports': imports,
                'functions': functions,
                'classes': classes,
                'line_count': len(content.splitlines())
            }
        except:
            return self._parse_generic(content, file_path, 'python')
    
    def _parse_vb6(self, content: str, file_path: Path) -> Dict[str, Any]:
        """Parse VB6 file format"""
        imports = re.findall(r'^\s*(Imports|Import)\s+([^\s]+)', content, re.MULTILINE)
        functions = re.findall(r'^\s*(Function|Sub)\s+([^\s(]+)', content, re.MULTILINE)
        classes = re.findall(r'^\s*Class\s+([^\s]+)', content, re.MULTILINE)
        
        return {
            'imports': [imp[1] for imp in imports],
            'functions': [func[1] for func in functions],
            'classes': classes,
            'line_count': len(content.splitlines())
        }
    
    def _parse_generic(self, content: str, file_path: Path, language: str) -> Dict[str, Any]:
        """Generic parser for other languages"""
        # Simple regex-based parsing as fallback
        imports = re.findall(r'import\s+[^\s;]+|require\([^)]+\)|using\s+[^;]+', content, re.IGNORECASE)
        functions = re.findall(r'function\s+([^\s(]+)|def\s+([^\s(]+)', content, re.IGNORECASE)
        
        return {
            'imports': imports,
            'functions': [func[0] or func[1] for func in functions if any(func)],
            'line_count': len(content.splitlines())
        }
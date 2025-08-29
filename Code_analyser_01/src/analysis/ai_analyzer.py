# src/analysis/ai_analyzer.py
import aiohttp
import json
from pathlib import Path
from typing import Dict, List, Any
from openai import AsyncOpenAI

# Import config directly (assuming simple config version)
try:
    from config import OPENAI_API_KEY, OPENAI_MODEL
except ImportError:
    # Fallback: try to load from environment directly
    import os
    from dotenv import load_dotenv
    load_dotenv()
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')

class AIAnalyzer:
    def __init__(self):
        # Check if API key is available
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found. Please check your .env file")
        
        self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL
    
    async def analyze_file(self, file_path: Path) -> Dict[str, Any]:
        """Analyze a code file using OpenAI"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Truncate very large files
            if len(content) > 8000:
                content = content[:4000] + "\n\n... [content truncated for analysis] ...\n\n" + content[-4000:]
            
            prompt = self._create_analysis_prompt(content, file_path)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert code analyst. Provide structured JSON analysis of code."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            analysis = json.loads(response.choices[0].message.content)
            analysis['file_path'] = str(file_path)
            analysis['file_name'] = file_path.name
            
            return analysis
            
        except Exception as e:
            return {
                'file_path': str(file_path),
                'error': str(e),
                'purpose': 'Analysis failed',
                'complexity': 'Unknown'
            }
    
    def _create_analysis_prompt(self, content: str, file_path: Path) -> str:
        """Create analysis prompt for OpenAI"""
        ext = file_path.suffix.lower()
        language = "unknown"
        
        # Simple language detection
        if ext == '.py':
            language = 'python'
        elif ext in ['.js', '.ts']:
            language = 'javascript'
        elif ext == '.java':
            language = 'java'
        elif ext == '.vb':
            language = 'vbnet'
        elif ext in ['.vbp', '.frm', '.bas', '.cls']:
            language = 'vb6'
        
        return f"""
        Analyze the following {language} code file and provide a JSON response with this structure:
        {{
          "purpose": "Brief description of what this code does",
          "key_functions": ["list", "of", "main", "functions"],
          "inputs_outputs": {{
            "inputs": ["what", "it", "expects"],
            "outputs": ["what", "it", "produces"]
          }},
          "dependencies": ["external", "libraries", "used"],
          "complexity": "Low/Medium/High",
          "key_algorithms": ["main", "algorithms", "used"],
          "potential_issues": ["any", "potential", "problems"]
        }}
        
        Code from {file_path.name}:
        ```{language}
        {content}
        ```
        
        Provide only valid JSON, no other text.
        """
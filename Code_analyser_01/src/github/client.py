# src/github/client.py
import aiohttp
import aiofiles
import subprocess
from pathlib import Path
from typing import Optional

class GitHubClient:
    async def clone_repository(self, repo_url: str, target_dir) -> Path:
        """Clone repository using git command"""
        # Ensure target_dir is a Path object
        if isinstance(target_dir, str):
            target_dir = Path(target_dir)
            
        try:
            result = subprocess.run(
                ['git', 'clone', repo_url, str(target_dir)],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                raise Exception(f"Git clone failed: {result.stderr}")
            
            return target_dir
            
        except subprocess.TimeoutExpired:
            raise Exception("Git clone timed out")
        except Exception as e:
            raise Exception(f"Failed to clone repository: {str(e)}")
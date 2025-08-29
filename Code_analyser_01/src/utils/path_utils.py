# src/utils/path_utils.py
from pathlib import Path
from typing import Union

def ensure_path(path: Union[str, Path]) -> Path:
    """Convert string to Path object if needed"""
    if isinstance(path, str):
        return Path(path)
    return path

def ensure_path_str(path: Union[str, Path]) -> str:
    """Convert Path object to string if needed"""
    if isinstance(path, Path):
        return str(path)
    return path
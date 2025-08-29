# test_path_fix.py
from pathlib import Path
from src.analysis.parser import CodeParser

def test_path_handling():
    print("Testing path handling...")
    
    parser = CodeParser()
    
    # Test with string path
    test_path_str = "."
    print(f"Testing with string: {test_path_str}")
    
    try:
        files = parser.find_code_files(test_path_str)
        print(f"Success! Found {len(files)} files with string path")
    except Exception as e:
        print(f"Error with string path: {e}")
    
    # Test with Path object
    test_path_obj = Path(".")
    print(f"Testing with Path object: {test_path_obj}")
    
    try:
        files = parser.find_code_files(test_path_obj)
        print(f"Success! Found {len(files)} files with Path object")
    except Exception as e:
        print(f"Error with Path object: {e}")

if __name__ == "__main__":
    test_path_handling()
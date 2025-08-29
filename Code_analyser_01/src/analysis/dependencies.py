# src/analysis/dependencies.py
import networkx as nx
from pathlib import Path
from typing import Dict, List, Any
from .parser import CodeParser
import config

class DependencyAnalyzer:
    def __init__(self):
        self.parser = CodeParser()
        self.graph = nx.DiGraph()
    
    def build_dependency_graph(self, repo_path) -> nx.DiGraph:
        """Build dependency graph for the entire repository"""
        # Ensure repo_path is a Path object
        if isinstance(repo_path, str):
            repo_path = Path(repo_path)
            
        code_files = self.parser.find_code_files(repo_path)
        
        for file_path in code_files:
            self._process_file_dependencies(file_path, repo_path)
        
        return self.graph
    
    def _process_file_dependencies(self, file_path, repo_path):
        """Process dependencies for a single file"""
        # Ensure both are Path objects
        if isinstance(file_path, str):
            file_path = Path(file_path)
        if isinstance(repo_path, str):
            repo_path = Path(repo_path)
            
        rel_path = str(file_path.relative_to(repo_path))
        self.graph.add_node(rel_path, type='file')
        
        analysis = self.parser.parse_file(file_path)
        
        for dependency in analysis.get('imports', []):
            self._add_dependency(rel_path, dependency, repo_path)
    
    def _add_dependency(self, source_file: str, dependency: str, repo_path: Path):
        """Add a dependency to the graph"""
        # Try to resolve local file dependencies
        if '.' in dependency and not dependency.startswith(('http', 'www')):
            # This might be a relative import
            possible_paths = self._resolve_local_dependency(source_file, dependency, repo_path)
            
            for dep_path in possible_paths:
                if dep_path.exists():
                    rel_dep_path = str(dep_path.relative_to(repo_path))
                    self.graph.add_edge(source_file, rel_dep_path, type='internal')
                    return
        
        # External dependency
        self.graph.add_edge(source_file, f"external:{dependency}", type='external')
    
    def _resolve_local_dependency(self, source_file: str, dependency: str, repo_path: Path) -> List[Path]:
        """Try to resolve local file dependencies"""
        source_dir = (repo_path / source_file).parent
        possible_paths = []
        
        # Handle different import patterns
        if dependency.startswith('.'):
            # Relative import
            import_path = source_dir / dependency
            possible_paths.append(import_path.with_suffix('.py'))
            possible_paths.append(import_path / '__init__.py')
        else:
            # Absolute import
            parts = dependency.split('.')
            possible_path = repo_path / '/'.join(parts)
            possible_paths.append(possible_path.with_suffix('.py'))
            possible_paths.append(possible_path / '__init__.py')
        
        return possible_paths
# src/visualization/graphviz.py
import graphviz
import networkx as nx
from pathlib import Path

class GraphVisualizer:
    def _sanitize_node_id(self, node: str) -> str:
        """Sanitize node ID to be compatible with Graphviz DOT format"""
        # Replace problematic characters with underscore
        return node.replace('.', '_').replace('/', '_').replace('\\', '_').replace(':', '_')
    
    def create_dependency_diagram(self, graph: nx.DiGraph, output_path: Path) -> Path:
        """Create dependency diagram using Graphviz"""
        dot = graphviz.Digraph(comment='Code Dependencies', format='png')
        # Add graph attributes to handle large graphs better
        dot.attr(rankdir='LR', concentrate='true', size='40,40', dpi='72', ratio='compress')
        
        # Add nodes
        for node in graph.nodes():
            node_id = self._sanitize_node_id(node)
            if node.startswith('external:'):
                dot.node(node_id, label=node[9:], shape='box', style='filled', 
                        fillcolor='lightgrey', color='darkgrey')
            else:
                dot.node(node_id, label=node, shape='ellipse', style='filled', 
                        fillcolor='lightblue', color='blue')
        
        # Add edges
        for source, target in graph.edges():
            source_id = self._sanitize_node_id(source)
            target_id = self._sanitize_node_id(target)
            dot.edge(source_id, target_id)
        
        # Render diagram
        dot.render(output_path.with_suffix(''), cleanup=True)
        return output_path
    
    def create_interactive_diagram(self, graph: nx.DiGraph, output_path: Path) -> Path:
        """Create interactive HTML diagram"""
        # This would use pyvis or similar for interactive diagrams
        pass
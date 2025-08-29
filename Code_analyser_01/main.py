# main.py
import streamlit as st
import tempfile
import asyncio
from pathlib import Path
import sys
import os
import nest_asyncio

# Enable nested event loops for Streamlit
nest_asyncio.apply()

# Add the src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.github.auth import GitHubAuthenticator
from src.github.client import GitHubClient
from src.analysis.parser import CodeParser
from src.analysis.ai_analyzer import AIAnalyzer
from src.analysis.dependencies import DependencyAnalyzer
from src.visualization.graphviz import GraphVisualizer
from src.database.models import DatabaseManager
import config

class CodeAnalysisApp:
    def __init__(self):
        self.gh_auth = GitHubAuthenticator()
        self.gh_client = GitHubClient()
        self.parser = CodeParser()
        self.ai_analyzer = AIAnalyzer()
        self.dep_analyzer = DependencyAnalyzer()
        self.visualizer = GraphVisualizer()
        
        # Initialize database with error handling
        try:
            self.db = DatabaseManager()
        except Exception as e:
            print(f"Database initialization failed: {e}")
            self.db = None
    
    async def analyze_repository(self, repo_url, max_depth=3):
        """Main analysis pipeline"""
        try:
            # Create output directory
            repo_name = repo_url.split('/')[-1].replace('.git', '')
            output_dir = config.OUTPUT_DIR / repo_name
            output_dir.mkdir(parents=True, exist_ok=True)
            
            st.write(f"📁 Output directory: {output_dir}")
            
            # Clone repository
            with tempfile.TemporaryDirectory() as temp_dir:
                st.write("🔍 Cloning repository...")
                temp_path = Path(temp_dir)
                repo_path = await self.gh_client.clone_repository(repo_url, temp_path)
                
                if not repo_path or not repo_path.exists():
                    raise Exception("Failed to clone repository")
                
                st.write("📊 Parsing code files...")
                # Parse code files
                code_files = self.parser.find_code_files(repo_path)
                st.write(f"✅ Found {len(code_files)} code files")
                
                if not code_files:
                    raise Exception("No code files found in repository")
                
                # Analyze dependencies
                st.write("🔗 Building dependency graph...")
                dependency_graph = self.dep_analyzer.build_dependency_graph(repo_path)
                
                # Generate visualizations
                st.write("🎨 Generating dependency diagram...")
                diagram_path = output_dir / 'dependency_graph.png'
                self.visualizer.create_dependency_diagram(dependency_graph, diagram_path)
                
                # AI Analysis (limit to 5 files for demo)
                st.write("🤖 Analyzing code with AI...")
                analysis_results = []
                files_to_analyze = code_files[:5]  # Limit for demo
                
                for i, file_path in enumerate(files_to_analyze):
                    st.write(f"   Analyzing file {i+1}/{len(files_to_analyze)}: {file_path.name}")
                    try:
                        analysis = await self.ai_analyzer.analyze_file(file_path)
                        analysis_results.append(analysis)
                        if self.db:
                            self.db.save_analysis(analysis)
                    except Exception as e:
                        st.error(f"Error analyzing {file_path}: {e}")
                        analysis_results.append({
                            'file_path': str(file_path),
                            'error': str(e),
                            'purpose': 'Analysis failed'
                        })
                
                # Generate comprehensive report
                st.write("📝 Generating report...")
                report_path = self.generate_report(analysis_results, dependency_graph, output_dir, repo_url)
                
                return {
                    'analysis_results': analysis_results,
                    'dependency_graph': dependency_graph,
                    'diagram_path': diagram_path,
                    'report_path': report_path,
                    'output_dir': output_dir,
                    'repo_name': repo_name
                }
                
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            raise
    
    def generate_report(self, analysis_results, dependency_graph, output_dir, repo_url):
        """Generate comprehensive analysis report"""
        try:
            report_content = self._create_report_content(analysis_results, dependency_graph, repo_url)
            report_path = output_dir / 'analysis_report.md'
            
            # First try to encode the content to catch any encoding issues
            report_content = report_content.encode('utf-8', errors='replace').decode('utf-8')
            with open(report_path, 'w', encoding='utf-8', errors='replace') as f:
                f.write(report_content)
            return report_path
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return None
    
    def _create_report_content(self, analysis_results, dependency_graph, repo_url):
        """Create markdown report content"""
        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content = [
            f"# Code Analysis Report: {repo_url}",
            f"\n**Generated on:** {current_time}",
            "\n## 📊 Summary",
            f"- **Total files analyzed:** {len(analysis_results)}",
            f"- **Total dependencies found:** {len(dependency_graph.edges()) if dependency_graph else 0}",
            f"- **Repository:** {repo_url}",
            "\n## 📋 File Analysis"
        ]
        
        for analysis in analysis_results:
            content.extend([
                f"\n### 📄 {analysis.get('file_path', 'Unknown')}",
                f"**Purpose:** {analysis.get('purpose', 'N/A')}",
                f"**Complexity:** {analysis.get('complexity', 'N/A')}",
            ])
            
            if 'key_functions' in analysis and analysis['key_functions']:
                content.append("\n**Key Functions:**")
                for func in analysis['key_functions']:
                    content.append(f"- {func}")
            
            if 'error' in analysis:
                content.append(f"\n**Error:** {analysis['error']}")
        
        content.extend([
            "\n## 🔗 Dependency Graph",
            "![Dependency Diagram](dependency_graph.png)",
            "\n## 🏗️ Architecture Insights",
            self._get_architecture_insights(dependency_graph, analysis_results)
        ])
        
        return "\n".join(content)
    
    def _get_current_time(self):
        """Get current time for report"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _get_architecture_insights(self, dependency_graph, analysis_results):
        """Generate architecture insights from analysis"""
        if not dependency_graph or not analysis_results:
            return "No architecture insights available."
        
        # Simple insights based on dependency graph
        insights = []
        
        if dependency_graph:
            num_nodes = len(dependency_graph.nodes())
            num_edges = len(dependency_graph.edges())
            insights.append(f"- **Graph Complexity:** {num_nodes} nodes, {num_edges} dependencies")
        
        # Count files by type
        file_types = {}
        for analysis in analysis_results:
            file_path = analysis.get('file_path', '')
            if file_path:
                ext = Path(file_path).suffix
                file_types[ext] = file_types.get(ext, 0) + 1
        
        if file_types:
            insights.append("\n- **File Type Distribution:**")
            for ext, count in file_types.items():
                insights.append(f"  - {ext}: {count} files")
        
        return "\n".join(insights)

def initialize_directories():
    """Create necessary directories"""
    directories = [
        config.OUTPUT_DIR,
        config.TEMP_DIR,
        Path('data'),
        Path('static')
    ]
    
    for directory in directories:
        directory.mkdir(exist_ok=True)
        print(f"Created directory: {directory}")

def main():
    st.set_page_config(page_title="AI Code Analyzer", layout="wide")
    st.title("🤖 AI-Powered Code Analysis & Dependency Visualization")
    
    # Initialize directories
    initialize_directories()
    
    app = CodeAnalysisApp()
    
    # Sidebar for input
    with st.sidebar:
        st.header("⚙️ Configuration")
        repo_url = st.text_input(
            "GitHub Repository URL", 
            placeholder="https://github.com/username/repository",
            help="Enter the full URL of the GitHub repository to analyze"
        )
        
        max_depth = st.slider("Analysis Depth", 1, 5, 3,
                             help="How deep to analyze the dependency tree")
        
        analyze_btn = st.button("🚀 Analyze Repository", type="primary")
    
    # Main content area
    if analyze_btn:
        if not repo_url:
            st.error("❌ Please enter a GitHub repository URL")
            return
        
        if not repo_url.startswith(('http://', 'https://')):
            st.error("❌ Please enter a valid URL starting with http:// or https://")
            return
        
        # Validate it's a GitHub URL
        if 'github.com' not in repo_url:
            st.warning("⚠️ This might not be a GitHub repository. Analysis may not work correctly.")
        
        with st.spinner("🔄 Analyzing repository... This may take a few minutes."):
            try:
                results = asyncio.run(app.analyze_repository(repo_url, max_depth))
                
                # Display results
                st.success("✅ Analysis completed!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("🔗 Dependency Diagram")
                    if results['diagram_path'].exists():
                        st.image(str(results['diagram_path']))
                    else:
                        st.warning("Dependency diagram not generated")
                
                with col2:
                    st.subheader("📊 Analysis Summary")
                    st.info(f"Repository: {repo_url}")
                    st.info(f"Files analyzed: {len(results['analysis_results'])}")
                    
                    # Download buttons
                    if results['report_path'].exists():
                        try:
                            with open(results['report_path'], 'r', encoding='utf-8', errors='replace') as f:
                                report_content = f.read()
                            
                            # Ensure content is properly encoded
                            report_content = report_content.encode('utf-8', errors='replace').decode('utf-8')
                            
                            st.download_button(
                                "📥 Download Full Report",
                                data=report_content,
                                file_name=f"{results['repo_name']}_analysis_report.md",
                                mime="text/markdown"
                            )
                        except Exception as e:
                            st.error(f"Error loading report: {str(e)}")
                
                # Show sample analysis results
                st.subheader("📋 Analysis Results")
                for i, analysis in enumerate(results['analysis_results']):
                    file_path = str(analysis.get('file_path', 'Unknown'))
                    with st.expander(f"File {i+1}: {file_path}"):
                        st.json(analysis)
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.info("💡 Tips: Make sure the repository is public and accessible.")

if __name__ == "__main__":
    main()
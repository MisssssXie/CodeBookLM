import os
import json
import uuid
from scanner.config import settings
from scanner.core.git_manager import GitManager
from scanner.core.analyzer import ProjectAnalyzer
from scanner.core.llm_service import LLMService

class Pipeline:
    def __init__(self):
        self.llm = LLMService()
        self.data_path = os.path.join("scanner", "data", "modules.json")

    def run(self, repo_url: str):
        repo_name = repo_url.split("/")[-1].replace(".git", "")
        print(f"--- Starting Pipeline for {repo_name} ---")
        
        # 1. Update/Clone Repo
        git_mgr = GitManager(repo_url, repo_name)
        repo = git_mgr.ensure_repo()
        # For first run, we process everything. Later we can pass diffs.
        git_mgr.pull_and_get_diff() 

        # 2. Analyze Structure
        analyzer = ProjectAnalyzer(git_mgr.repo_path)
        structure = analyzer.get_structure()
        
        modules_data = []
        
        # 3. Process each module with LLM
        for module_name, file_paths in structure.items():
            if module_name == "Root": continue # Skip root for now
            
            print(f"Processing Module: {module_name}...")
            
            # Prepare context
            context = analyzer.read_module_summary(module_name, file_paths)
            
            # Generate Title/Description
            info = self.llm.generate_module_info(module_name, context)
            
            # Generate Flowchart
            # Only use logic files for flowchart prompt to save tokens
            logic_context = context # Already trimmed in analyzer
            chart = self.llm.generate_mermaid_flowchart(module_name, logic_context)
            
            modules_data.append({
                "id": str(uuid.uuid4()),
                "module_key": module_name,
                "title": info.get("title", module_name),
                "description": info.get("description", "No description available."),
                "chart": chart,
                "files": file_paths
            })
            
        # 4. Save to JSON (Simulate DB)
        self._save_results(modules_data)
        print(f"--- Pipeline Finished. Saved {len(modules_data)} modules. ---")
        return modules_data

    def _save_results(self, data):
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


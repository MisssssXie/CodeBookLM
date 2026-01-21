import os
from typing import List, Dict, Any

class ProjectAnalyzer:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.ignore_dirs = {'.git', 'node_modules', 'dist', 'build', '.next', 'venv', '__pycache__'}
        self.code_extensions = {'.ts', '.tsx', '.js', '.jsx', '.py', '.swift', '.kt', '.java', '.go', '.rs'}

    def get_structure(self) -> Dict[str, Any]:
        """
        Traverses the repo and returns a structure mapping:
        {
            "modules": {
                "Auth": ["/Features/Auth/Login.swift", ...],
                "Payment": ["/Features/Payment/Manager.swift", ...]
            }
        }
        For MVP, we use top-level folders as 'Modules'.
        """
        modules = {}
        
        # Walk only the top levels effectively? 
        # Actually, let's walk everything and group by the first significant directory.
        
        for root, dirs, files in os.walk(self.repo_path):
            # Modifier dirs in-place to prune ignored ones
            dirs[:] = [d for d in dirs if d not in self.ignore_dirs]
            
            for file in files:
                _, ext = os.path.splitext(file)
                if ext in self.code_extensions or file == 'README.md':
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, self.repo_path)
                    
                    # Heuristic: The first directory in the relative path is the "Module"
                    parts = rel_path.split(os.sep)
                    if len(parts) > 1:
                        top_level = parts[0]
                        # If top level is generic, dig one level deeper
                        if top_level.lower() in ['features', 'src', 'app', 'androidapp', 'iosapp', 'server'] and len(parts) > 2:
                            module_name = f"{parts[0]}/{parts[1]}"
                        else:
                            module_name = top_level
                            
                        if module_name not in modules:
                            modules[module_name] = []
                        modules[module_name].append(rel_path)
                    else:
                        # Root files
                        if "Root" not in modules:
                            modules["Root"] = []
                        modules["Root"].append(rel_path)
                        
        return modules

    def read_module_summary(self, module_name: str, file_paths: List[str]) -> str:
        """
        Reads README.md or the first few lines of the largest code file in the module to prepare a context for LLM.
        """
        context = f"Module: {module_name}\nFiles: {len(file_paths)}\n\n"
        
        # Priority 1: README.md
        readme = next((f for f in file_paths if f.endswith('README.md')), None)
        if readme:
            try:
                with open(os.path.join(self.repo_path, readme), 'r', encoding='utf-8', errors='ignore') as f:
                    context += f"--- README.md ---\n{f.read()[:1000]}\n"
            except Exception:
                pass
        
        # Priority 2: Largest code file (heuristic for 'Main' file)
        # Sort by size? or just pick a random one? Let's pick a few.
        code_files = [f for f in file_paths if not f.endswith('.md')]
        for fpath in code_files[:2]: # First 2 files
            try:
                full_path = os.path.join(self.repo_path, fpath)
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()[:500] # First 500 chars
                    context += f"--- {fpath} ---\n{content}\n"
            except Exception:
                pass
                
        return context

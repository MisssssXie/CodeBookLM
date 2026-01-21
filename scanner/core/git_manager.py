import os
import git
from typing import List, Optional
from scanner.config import settings

class GitManager:
    def __init__(self, repo_url: str, repo_name: str):
        self.repo_url = repo_url
        self.repo_name = repo_name
        self.repo_path = os.path.join(settings.REPO_STORAGE_PATH, repo_name)
        
    def ensure_repo(self) -> git.Repo:
        """Clones the repo if it doesn't exist, otherwise returns the existing repo object."""
        if not os.path.exists(self.repo_path):
            print(f"Cloning {self.repo_name} from {self.repo_url}...")
            
            auth_url = self.repo_url
            if "github.com" in self.repo_url and settings.GITHUB_TOKEN:
                 auth_url = self.repo_url.replace("https://", f"https://{settings.GITHUB_TOKEN}@")
            elif settings.GITEA_TOKEN: # Assume Gitea if token exists and not github
                 # Simple heuristic, or check domain from config
                 auth_url = self.repo_url.replace("https://", f"https://{settings.GITEA_TOKEN}@")
                 
            os.makedirs(self.repo_path, exist_ok=True)
            return git.Repo.clone_from(auth_url, self.repo_path)
        else:
            print(f"Repo {self.repo_name} found at {self.repo_path}.")
            return git.Repo(self.repo_path)

    def pull_and_get_diff(self) -> List[str]:
        """Pulls the latest changes and returns a list of modified filenames."""
        repo = self.ensure_repo()
        origin = repo.remotes.origin
        
        # Get current head commit
        head_before = repo.head.commit
        
        print("Pulling latest changes...")
        origin.pull()
        
        head_after = repo.head.commit
        
        if head_before == head_after:
            print("No new changes.")
            return []
            
        # Get diff
        diff_index = head_before.diff(head_after)
        
        changed_files = []
        for diff_item in diff_index:
            # We care about the file path
            if diff_item.a_path:
                changed_files.append(diff_item.a_path)
            elif diff_item.b_path:
                changed_files.append(diff_item.b_path)
                
        # Remove duplicates
        return list(set(changed_files))

import yaml
import requests
from langchain_core.tools import tool

# 1. LOAD CONFIG (Optional, but good for setting a "preferred" branch)
with open("config/settings.yaml", "r") as file:
    config = yaml.safe_load(file)

# 2. THE TOOL
@tool
def fetch_github_readme(repo_name: str) -> str:
    """
    Fetches the README.md file from a public GitHub repository by trying 
    common branches (main, master) and filename variations.
    """
    # Define the variations to try
    branches = ["main", "master"]
    filenames = ["README.md", "readme.md", "README.MD"]

    # Nested loop: Try every combination until one works!
    for branch in branches:
        for filename in filenames:
            url = f"https://raw.githubusercontent.com/{repo_name}/{branch}/{filename}"
            
            print(f"📡 Trying: {branch}/{filename}...")
            response = requests.get(url)
            
            if response.status_code == 200:
                print(f"✅ Success! Found README on branch: '{branch}'")
                # Return the content (truncated so the LLM doesn't get overwhelmed)
                return f"SOURCE: {url}\n\n" + response.text[:1500] + "\n...[TRUNCATED]"

    # If the loops finish without a 200 status code
    return f"❌ Error: Could not find a README in '{repo_name}' on 'main' or 'master' branches."
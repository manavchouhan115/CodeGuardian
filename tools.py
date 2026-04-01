import subprocess
import os
import git
from langchain_core.tools import tool

def clone_repo(repo_url: str, target_dir: str):
    """Clones a git repository to the specified target directory."""
    try:
        if not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
            git.Repo.clone_from(repo_url, target_dir)
            return f"Successfully cloned {repo_url} into {target_dir}"
        else:
            return f"Directory {target_dir} already exists. Skipping clone."
    except Exception as e:
        return f"Failed to clone repository: {str(e)}"

@tool
def run_static_analysis(repo_path: str) -> str:
    """Runs flake8 and pylint on the given repository path and returns the results."""
    results = "### Flake8 Results ###\n"
    try:
        # Run flake8
        flake8_run = subprocess.run(["flake8", "."], cwd=repo_path, capture_output=True, text=True)
        results += flake8_run.stdout + "\n" + flake8_run.stderr
    except Exception as e:
        results += f"Failed to run flake8: {str(e)}\n"
        
    results += "\n### Pylint Results ###\n"
    try:
        # Run pylint on all python files
        py_files = []
        for root, _, files in os.walk(repo_path):
            if '.venv' in root or '.git' in root or '.pytest_cache' in root: continue
            for file in files:
                if file.endswith('.py'):
                    # Get relative path for pylint
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    py_files.append(rel_path)
        if py_files:
            pylint_run = subprocess.run(["pylint"] + py_files, cwd=repo_path, capture_output=True, text=True)
            results += pylint_run.stdout + "\n" + pylint_run.stderr
        else:
            results += "No python files found for pylint.\n"
    except Exception as e:
        results += f"Failed to run pylint: {str(e)}\n"
        
    return results

@tool
def run_tests(repo_path: str) -> str:
    """Runs pytest on the given repository path and returns the results."""
    try:
        pytest_run = subprocess.run(["pytest"], cwd=repo_path, capture_output=True, text=True)
        return "### Pytest Results ###\n" + pytest_run.stdout + "\n" + pytest_run.stderr
    except Exception as e:
        return f"Failed to run pytest: {str(e)}"

@tool
def read_file(file_path: str) -> str:
    """Reads the contents of a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@tool
def write_file(file_path: str, content: str) -> str:
    """Writes the given content to the file, overwriting existing content."""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

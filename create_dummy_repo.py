import os
import subprocess
import shutil

def create_dummy_repo():
    repo_dir = os.path.join(os.getcwd(), "dummy_repo_src")
    if not os.path.exists(repo_dir):
        os.makedirs(repo_dir)

    cloned_dir = os.path.join(os.getcwd(), "repos", "dummy_repo_src")
    if os.path.exists(cloned_dir):
        # On Windows, git directories can sometimes have read-only files blocking rmtree, so we use an error handler
        def remove_readonly(func, path, excinfo):
            os.chmod(path, 0o777)
            func(path)
        shutil.rmtree(cloned_dir, onerror=remove_readonly)


    math_code = """def add_nums(a, b):
    # This function has an unused variable, missing docstring, and a bug in addition
    c = 10 
    return a - b 
"""
    
    test_code = """from math_funcs import add_nums

def test_add_nums():
    assert add_nums(2, 3) == 5
"""

    with open(os.path.join(repo_dir, "math_funcs.py"), "w") as f:
        f.write(math_code)
    
    with open(os.path.join(repo_dir, "test_math.py"), "w") as f:
        f.write(test_code)

    # init git
    subprocess.run(["git", "init"], cwd=repo_dir)
    subprocess.run(["git", "add", "."], cwd=repo_dir)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_dir)
    subprocess.run(["git", "commit", "-m", "Initial commit with bugs"], cwd=repo_dir)
    
    repo_uri = repo_dir.replace(chr(92), '/')
    print(f"Dummy repo created at {repo_dir}")
    print(f"You can clone it using URL: file:///{repo_uri}")

if __name__ == "__main__":
    create_dummy_repo()

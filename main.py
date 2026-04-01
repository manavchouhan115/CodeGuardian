import os
import subprocess
from agent import code_guardian_app

def evaluate_repo(repo_url: str):
    print(f"\n{'='*50}")
    print(f"Starting CodeGuardian for: {repo_url}")
    print(f"{'='*50}\n")
    
    initial_state = {
        "repo_url": repo_url,
        "repo_path": "",
        "analysis_results": "",
        "plan": "",
        "current_iteration": 0,
        "is_fixed": False,
        "messages": []
    }
    
    # Run the graph
    try:
        events = code_guardian_app.stream(initial_state, config={"recursion_limit": 50})
        
        final_state_snapshot = None
        for event in events:
            for node_name, state_update in event.items():
                print(f"--- Finished Node: {node_name} ---")
                
                # Check metrics/info after analyze node
                if node_name == "analyze":
                    print(f"Iteration: {state_update.get('current_iteration', 1)}")
        
        # To get the final state cleanly
        state = final_state_snapshot
        if state and state.get('is_fixed'):
            print(f"\nSuccess: Issues in {repo_url} were fixed!")
        else:
            print(f"\nFailed: Could not fix all issues in {repo_url} within iteration limit.")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Agent execution encountered an error: {e}")

    print(f"\n{'='*50}")
    print("Execution Finished.")
    print(f"{'='*50}\n")

if __name__ == "__main__":
    # Create the dummy repo
    print("Setting up dummy repo...")
    subprocess.run(["python", "create_dummy_repo.py"])
    
    repo_uri = os.path.join(os.getcwd(), "dummy_repo_src").replace(chr(92), '/')
    test_repo_url = f"file:///{repo_uri}"
    
    evaluate_repo(test_repo_url)

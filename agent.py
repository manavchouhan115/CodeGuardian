import os
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from state import CodeGuardianState
from tools import clone_repo, run_static_analysis, run_tests, read_file, write_file

# Initialize LLM
# Utilizing Groq as per user request
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

def clone_node(state: CodeGuardianState):
    repo_url = state["repo_url"]
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    target_dir = os.path.join(os.getcwd(), "repos", repo_name)
    print(f"[*] Cloning {repo_url} to {target_dir}")
    clone_repo(repo_url, target_dir)
    return {"repo_path": target_dir}

def analyze_node(state: CodeGuardianState):
    repo_path = state["repo_path"]
    print(f"[*] Running analysis on {repo_path}")
    results = run_static_analysis.invoke(repo_path)
    test_results = run_tests.invoke(repo_path)
    full_results = f"{results}\n{test_results}"
    
    current_iter = state.get("current_iteration", 0) + 1
    return {"analysis_results": full_results, "current_iteration": current_iter}

def plan_node(state: CodeGuardianState):
    results = state["analysis_results"]
    print(f"[*] Planning fixes based on analysis...")
    prompt = f"""You are an expert senior software engineer.
Review the following static analysis and test results for a Python repository.
Create a step-by-step plan to fix the issues. Specify which files need to be modified and what changes should be made.
If the results show no errors or test failures (e.g., 0 errors for flake8/pylint, and all tests pass), simply output exactly 'NO_ISSUES_FOUND', and nothing else.

Results:
{results}
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    plan = response.content
    print(f"[*] Plan generated:\n{plan}\n")
    
    is_fixed = plan.strip() == "NO_ISSUES_FOUND" or "exactly 'NO_ISSUES_FOUND'" not in plan and plan.strip().endswith("NO_ISSUES_FOUND")
    
    # Simpler and more robust: just check if the plan is exactly a few words and contains the trigger
    if not is_fixed:
        is_fixed = "NO_ISSUES_FOUND" in plan and len(plan) < 50
    
    return {"plan": plan, "is_fixed": is_fixed}

edit_agent = create_react_agent(
    llm, 
    tools=[read_file, write_file]
)

def edit_node(state: CodeGuardianState):
    plan = state["plan"]
    repo_path = state["repo_path"].replace('\\', '/')
    print(f"[*] Applying fixes...")
    
    prompt = f"""You are a strict coding agent. Your task is to apply fixes to the repository located at {repo_path}.
Here is the exact plan to follow:
{plan}

IMPORTANT RULES:
1. Use the 'read_file' tool to read files. Provide the absolute path using forward slashes (e.g., {repo_path}/filename.py).
2. Use the 'write_file' tool to overwrite files. Provide the absolute path using forward slashes and the FULL replacement code.
3. You must use the bound tools immediately. Do not generate fake XML or fake JSON block annotations for tool calls. Rely on the pure API tool calling specification.
4. Reply with a simple confirmation sentence when you are done.
"""
    response = edit_agent.invoke({"messages": [HumanMessage(content=prompt)]})
    return {"messages": response["messages"]}

def should_continue(state: CodeGuardianState):
    if state["is_fixed"]:
        print("[*] No issues found. Finishing.")
        return END
    if state["current_iteration"] > 3: # Max 3 iterations
        print("[*] Reached max iterations (3). Finishing.")
        return END
    
    print("[*] Issues found, continuing to Edit node.")
    return "edit"

# Build the graph
workflow = StateGraph(CodeGuardianState)

workflow.add_node("clone", clone_node)
workflow.add_node("analyze", analyze_node)
workflow.add_node("plan", plan_node)
workflow.add_node("edit", edit_node)

workflow.add_edge(START, "clone")
workflow.add_edge("clone", "analyze")
workflow.add_edge("analyze", "plan")
workflow.add_conditional_edges("plan", should_continue, {END: END, "edit": "edit"})
workflow.add_edge("edit", "analyze")

code_guardian_app = workflow.compile()

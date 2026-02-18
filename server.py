import os
import subprocess
from github import Github
from mcp.server.fastmcp import FastMCP

# 1. Initialize the FastMCP Server
# This name is what your client will see during discovery
app = FastMCP("pr-and-testing-tools")

# 2. Initialize the PyGithub client
# Ensure your GITHUB_TOKEN is exported in your terminal session
github_client = Github(os.getenv("GITHUB_TOKEN"))

# --- TOOL 1: FETCH REMOTE GITHUB DATA ---
@app.tool()
def fetch_pr_details(repo_name: str, pr_number: int) -> str:
    """
    Fetches details, file diffs, and failing CI/CD test logs for a given GitHub Pull Request.
    """
    try:
        repo = github_client.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        
        response = f"Analyzing PR #{pr_number} - '{pr.title}':\n"
        response += f"- Status: {pr.state}\n"
        response += f"- Changed Files: {pr.changed_files}\n\n"
        
        # Fetch CI/CD Test Results from GitHub Actions
        response += "--- CI/CD TEST RESULTS ---\n"
        head_commit = repo.get_commit(pr.head.sha)
        check_runs = head_commit.get_check_runs()
        
        failed_logs_found = False
        for run in check_runs:
            if run.conclusion == "failure":
                failed_logs_found = True
                response += f"\n❌ Failed Check: {run.name}\n"
                
                # Extract logs (truncated to 2000 chars for LLM context limits)
                if run.output.text:
                    response += f"Logs:\n```text\n{run.output.text[:2000]}\n...\n```\n"
                elif run.output.summary:
                    response += f"Summary:\n```text\n{run.output.summary[:2000]}\n...\n```\n"
        
        if not failed_logs_found:
            response += "✅ No failing CI/CD checks found for the latest commit.\n\n"

        # Fetch actual code changes
        response += "\n--- FILE CHANGES (DIFFS) ---\n"
        for file in pr.get_files():
            response += f"\nFile: {file.filename}\n"
            if file.patch:
                response += f"Diff:\n```diff\n{file.patch}\n```\n"
                
        return response
        
    except Exception as e:
        return f"Error fetching PR details from GitHub: {str(e)}"

# --- TOOL 2: WRITE CODE TO LOCAL DISK ---
@app.tool()
def save_to_file(file_path: str, content: str) -> str:
    """
    Saves or overwrites a file on the local disk with the provided content.
    Use this to apply the refactored code or bug fixes you generate.
    """
    try:
        abs_path = os.path.abspath(file_path)
        # Create directories if they don't exist
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        
        with open(abs_path, "w") as f:
            f.write(content)
            
        return f"✅ Successfully saved to {abs_path}"
    except Exception as e:
        return f"❌ Error saving file: {str(e)}"

# --- TOOL 3: VERIFY WORK WITH LOCAL TESTS ---
@app.tool()
def run_local_tests(directory: str = ".") -> str:
    """
    Runs pytest in the specified local directory and returns the output.
    Use this to verify if your fixes actually solved the problem.
    """
    try:
        # Executes pytest and captures output
        result = subprocess.run(
            ["pytest", "--tb=short"], 
            cwd=os.path.abspath(directory),
            capture_output=True, 
            text=True
        )
        
        output = result.stdout + "\n" + result.stderr
        status = "✅ PASS" if result.returncode == 0 else "❌ FAIL"
        
        return f"Local Test Results ({status}):\n{output}"
    except Exception as e:
        return f"Error running tests: {str(e)}"

@app.tool()
def git_create_branch(branch_name: str, directory: str = ".") -> str:
    """
    Creates and switches to a new git branch. 
    Use this before making changes to keep the main branch safe.
    """
    try:
        path = os.path.abspath(directory)
        # Create and checkout a new branch
        subprocess.run(["git", "checkout", "-b", branch_name], cwd=path, check=True, capture_output=True, text=True)
        return f"✅ Created and switched to branch: {branch_name}"
    except subprocess.CalledProcessError as e:
        return f"❌ Error creating branch: {e.stderr}"

@app.tool()
def git_commit_changes(message: str, directory: str = ".") -> str:
    """
    Stages all local changes and creates a git commit.
    Use this after you have saved fixes to files and verified them with tests.
    """
    try:
        path = os.path.abspath(directory)
        # Stage all changes
        subprocess.run(["git", "add", "."], cwd=path, check=True)
        # Commit with the provided message
        result = subprocess.run(["git", "commit", "-m", message], cwd=path, check=True, capture_output=True, text=True)
        return f"✅ Changes committed: {message}\n{result.stdout}"
    except subprocess.CalledProcessError as e:
        return f"❌ Error committing: {e.stderr}"

@app.tool()
def git_status(directory: str = ".") -> str:
    """
    Checks the current git status (branch name, staged/unstaged files).
    """
    try:
        path = os.path.abspath(directory)
        result = subprocess.run(["git", "status"], cwd=path, capture_output=True, text=True)
        return f"Git Status:\n{result.stdout}"
    except Exception as e:
        return f"❌ Error checking status: {str(e)}"

# 3. Standard entry point for FastMCP
if __name__ == "__main__":
    app.run()
    
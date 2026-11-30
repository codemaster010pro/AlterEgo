import queue
import subprocess
from typing import Any
import os
from concurrent.futures import ThreadPoolExecutor
import shutil
import uuid
import time
import re

def merge_dict(existing: dict, new_input: dict):
    updated = existing.copy()
    updated.update(new_input)
    return updated

def overwrite_append_list(existing: list[dict], new_input: list[dict]):
    if new_input == []:
        return []
    return existing + new_input

def extract_python_code(text: str) -> str | None:
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None

def resolve_opencode_binary() -> str:
    npm_cmd = os.path.join(os.environ.get("APPDATA", ""), "npm", "opencode.cmd")
    if os.path.exists(npm_cmd):
        return npm_cmd
    found = shutil.which("opencode")
    if found:
        return found
    raise FileNotFoundError("Could not find opencode.cmd or opencode on PATH.")


def read_and_remove_file(file_path: str, retries: int = 20, delay: float = 0.2) -> str:
    content = ""
    for attempt in range(retries):
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            break
        except PermissionError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)

    for attempt in range(retries):
        try:
            os.remove(file_path)
            break
        except PermissionError:
            if attempt == retries - 1:
                # Don't fail the task if reading succeeded but cleanup is still locked
                break
            time.sleep(delay)

    return content

def run_opencode(task:str,task_id:int, result:queue.Queue[Any]):
    """Runs a single OpenCode task and puts the output into a thread-safe Queue."""
    temp_dir = os.path.join(os.getcwd(), ".alterego_tmp")
    os.makedirs(temp_dir, exist_ok=True)
    full_file_path = os.path.join(temp_dir, f"opencode_{task_id}_{uuid.uuid4().hex[:8]}.py")
    prompt_file = os.path.relpath(full_file_path, os.getcwd()).replace("\\", "/")

    prompt = f"{task}. Save the code in a file named {prompt_file} and return the file name only."
    
    try:
        opencode_bin = resolve_opencode_binary()
        cmd = [opencode_bin, "run", prompt]
        
        process = subprocess.run(
            cmd,
            input="y\n",
            capture_output=True,
            encoding="utf-8",
            text=True,
            errors="replace",
            check=True,
            timeout=90
        )
        
        if os.path.exists(full_file_path):
            code_content = read_and_remove_file(full_file_path).strip()
            if code_content:
                result.put({
                    "task_id": task_id,
                    "status": "success",
                    "code": code_content,
            })
                return
        extracted = extract_python_code(process.stdout or "")
        if extracted:
            result.put({
                "task_id": task_id,
                "status": "success",
                "code": extracted,
            })
                
        else:
            result.put({
                "task_id": task_id,
                "status": "error",
                "error": f"No code file or markdown code block found. stdout: {process.stdout!r}",
            })
            
    except subprocess.CalledProcessError as e:
        result.put({
            "task_id": task_id,
            "status": "error",
            "error": f"CLI error: {e.stderr}"
        })
        
    except subprocess.TimeoutExpired as e:
        result.put({
            "task_id": task_id,
            "status": "error",
            "error": f"Opencode execution timed out after 90 seconds."
        })
        
    except Exception as e:
        result.put({
            "task_id": task_id,
            "status": "error",
            "error": f"Unexpected error: {e!r}"
        })
        
def opencoder_worker_node(tasks: list[str]):
    """Runs OpenCode tasks in parallel using a thread pool executor."""
    Max_Active_Tasks = tasks[:4]
    results_queue: queue.Queue[Any] = queue.Queue()
    with ThreadPoolExecutor(max_workers=4) as executor:
        for task_id, task in enumerate(Max_Active_Tasks,start=1):
            executor.submit(run_opencode, task, task_id, results_queue)
            
    outputs = []
    while not results_queue.empty():
        outputs.append(results_queue.get())
        
    outputs.sort(key=lambda x: x["task_id"])
    return outputs

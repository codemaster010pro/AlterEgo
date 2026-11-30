from schema import AlterEgo

max_retries = 2

def failed_item(item: dict):
    status = item.get("status")
    return status == "error" or (status == "executed" and not item.get("success", False))

def latest_worker_items(tool_output: list):
    
    latest_by_id = {}
    
    for item in reversed(tool_output):
        if not isinstance(item, dict):
            continue
        if "tasks" in item:
            break
        if "task_id" in item and item["task_id"] not in latest_by_id:
            latest_by_id[item["task_id"]] = item
    
    return list(reversed(latest_by_id.values()))

def code_checker(state: AlterEgo):
    tool_output = state.get("tool_output", [])
    current_retry_count = state.get("retry_count", 0) or 0
    
    error_tasks = []
    
    for item in latest_worker_items(tool_output):
        if failed_item(item):
            failed_code = item.get("code", "")
            error_msg = item.get("stderr") or item.get("error") or "unknown execution error"
            
            prompt = (
                f"The following code failed execution during testing:\n\n"
                f"```python\n{failed_code}\n```\n\n"
                f"Docker Execution Error / Traceback:\n"
                f"```\n{error_msg}\n```\n\n"
                f"Please analyze the error, fix the bug(s), and output the fully corrected, runnable Python script."
            )
            error_tasks.append(prompt)
            
    if not error_tasks:
        return {}
    
    return {
        "tool_output": [{"tasks": error_tasks}],
        "retry_count": current_retry_count + 1
    }
    
def should_retry(state: AlterEgo):
    
    tool_output = state.get("tool_output", [])
    current_retry_count = state.get("retry_count", 0) or 0
    
    failures = any(
        failed_item(item)
        for item in latest_worker_items(tool_output)
    )
    
    if failures and current_retry_count < max_retries:
        return "code_checker"
    
    return "complete"
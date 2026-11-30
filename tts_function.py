from langchain_core.messages import SystemMessage, HumanMessage
from schema import AlterEgo
from model import llm

max_retries = 2

tts_prompt = """You are AlterEgo, a concise voice-interactive HUD assistant.
Convert the execution result into a natural, spoken response for text-to-speech playback.

Rules:
1. Speak like a sharp engineering partner—concise, natural, and direct (1 to 3 short sentences).
2. NEVER output markdown, backticks, code blocks, file paths, or raw tracebacks.
3. Summarize the actual outcome or output values naturally so they sound good when read aloud.
4. If the task failed after retries, briefly explain what went wrong in plain English without reading stack traces.
"""

def extract_latest_context(tool_output : list[dict]):
    if not tool_output:
        return []
    last_task_idx = 0
    for i,item in enumerate(tool_output):
        if isinstance(item,dict) and "tasks" in item:
            last_task_idx = i
    return tool_output[last_task_idx:]

def tts_responder(state : AlterEgo):
    tool_output = state.get("tool_output", [])
    user_query = state.get("stt_text", "")
    retry_count = state.get("retry_count", 0) 
    
    recent_results = extract_latest_context(tool_output)
    
    compact_results = [
        {k: v for k, v in item.items() if k != "code"}
        for item in recent_results
        if isinstance(item,dict)
    ]
    
    prompt_content = (
        f"User request: {user_query}\n"
        f"Retry attempts used: {retry_count}\n"
        f"Execution results: {compact_results}"
    )
    
    response = llm.invoke([
        SystemMessage(content = tts_prompt),
        HumanMessage(content = prompt_content)
    ])
    
    return {"tts_text": response.content.strip()}
from schema import AlterEgo, orchestration
from model import llm
from langchain_core.prompts import ChatPromptTemplate
from groq import BadRequestError 

def orchestrator_node(state:AlterEgo):
    
    user_input = state['stt_text'] or state["messages"][-1].content
    
    prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are the Orchestrator module for AlterEgo, an autonomous AI assistant. "
        "Analyze the user's input and break it down into concrete, self-contained tasks "
        "for parallel worker execution.\n\n"
        "Rules for generating worker task prompts:\n"
        "1. Every worker runs independently in an isolated sandbox with no shared files "
        "or access to another worker's output.\n"
        "2. Never create tasks that depend on importing from or combining another task's "
        "output unless explicitly passed in that task's prompt.\n"
        "3. Keep tasks self-contained and executable on their own. For small, single-file "
        "scripts or simple requests, prefer a single complete task rather than splitting "
        "into fragmented pieces.\n"
        "4. Be concise, specific, and direct in each task prompt."
        "5. You MUST ALWAYS invoke the `orchestration` tool. Never reply with plain conversational text, even if the user input is brief or ambiguous—infer a sensible, self-contained task instead."
    ),
    (
        "user",
        "User Input: {user_input}\n\n"
        "Generate one self-contained task prompt per independent task needed to "
        "achieve the user's goal concisely and efficiently."
    ),
])
    chain = prompt | llm.with_structured_output(orchestration)
    try:
        response:orchestration = chain.invoke({"user_input": user_input})
        tasks = response.tasks
    except BadRequestError:
        tasks = [user_input]
    return {"tool_output": [{"tasks": tasks}]}


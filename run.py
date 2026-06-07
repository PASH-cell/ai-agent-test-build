import os, sys
import dotenv
from fastapi.agents import graph
import agents.utils
from agents.utils import llm_call
for chunk in llm_call("Count to 5 slowly", stream=True):
    print(chunk, end="", flush=True)

dotenv.load_dotenv()


task = sys.argv[1] if len(sys.argv) > 1 else "Test task"
state = {
    "task": task, "subtasks": [], "results": {}, "feedback": "",
    "attempts": 0, "status": "RUN",
    "memory": open("memory/memory_v1.md").read(),
    "rubric": "Complete the task fully, cite sources if used",
    "hidden_tests": "No fake citations. No filler text.",
    "max_attempts": int(os.environ("MAX_ATTEMPTS", 3)),
    "final_output": ""
}
result = graph.invoke(state)
agents.utils.log_session(task, result)

if result["status"] == "HUMAN_REQUIRED":
    print(f"❌ ESCALATED: {result['final_output']}")
else:
    print(f"✅ DONE: {result['final_output']}")
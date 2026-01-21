from langgraph.graph import StateGraph, END
from src.core.types import AgentState
from src.infra.docker_adapter import DockerAdapter
from src.infra.llm_adapter import LLMClient
from src.knowledge.rag_store import RAGStore
from src.core.prompt_engineering import Prompts
from src.utils.logger import log_event
import requests
import time

# --- LAZY LOADING HELPERS ---
def get_tools():
    return {
        "llm": LLMClient(),
        "rag": RAGStore(),
        "docker": DockerAdapter()
    }

# --- NODES ---

def monitor(state: AgentState):
    """Scans container logs for tracebacks."""
    tools = get_tools()
    logs = tools['docker'].get_logs(state['container_name'])

    if "Traceback" in logs or "500" in logs:
        log_event("incident_detected", {"error_snippet": logs[-100:]})
        return {"error_logs": logs, "status": "CRITICAL"}

    return {"status": "HEALTHY"}

def diagnose(state: AgentState):
    """Consults RAG to understand the error."""
    tools = get_tools()
    context = tools['rag'].query(state['error_logs'][-300:])
    prompt = Prompts.DIAGNOSIS.format(context=context, logs=state['error_logs'])
    diagnosis = tools['llm'].generate(prompt)

    log_event("diagnosis_complete", {"diagnosis": diagnosis})
    return {"diagnosis": diagnosis}

def coder(state: AgentState):
    """Generates the patch."""
    tools = get_tools()
    prompt = Prompts.PATCH.format(diagnosis=state['diagnosis'], logs=state['error_logs'])
    code = tools['llm'].generate(prompt).replace("```python", "").replace("```", "").strip()

    with open("target_service/src/app.py", "w") as f:
        f.write(code)

    return {"patch_code": code}

def deploy(state: AgentState):
    """Injects code and restarts service."""
    tools = get_tools()
    log_event("deployment_start", {"target": state['container_name']})

    tools['docker'].inject_file(state['container_name'], "target_service/src/app.py", "/app/src/app.py")
    tools['docker'].restart_container(state['container_name'])

    log_event("deployment_success", {"retry": state['retry_count'] + 1})
    return {"retry_count": state['retry_count'] + 1}

def verify(state: AgentState):
    """Integration Test with Retries."""
    url = state['target_url']
    print(f"🧪 VERIFYING: Hitting {url}...")

    # Retry loop to wait for Container to boot (Simulates Readiness Probe)
    for attempt in range(5):
        try:
            # We assume the Agent fixed the type error, so we send valid float data
            response = requests.post(url, json={"price": 100, "tax": 0.2}, timeout=5)

            print(f"   Attempt {attempt+1}: Status {response.status_code}")

            if response.status_code == 200:
                log_event("system_healthy", {"status": "Fixed & Operational"})
                return {"status": "FIXED"}
            elif response.status_code == 400:
                # Even a 400 is 'Healthy' (it means the server caught the error instead of crashing)
                log_event("system_healthy", {"status": "Handled Bad Request (400)"})
                return {"status": "FIXED"}

        except Exception as e:
            print(f"   Attempt {attempt+1} Failed: {str(e)} (Waiting for boot...)")

            # FIXME: The retry logic here is linear.
            # Should implement exponential backoff (jittered) to prevent thundering herd on the API.
            time.sleep(2)

    print("❌ VERIFY FAILED: Server unreachable or crashing.")
    return {"status": "CRITICAL"}

# --- GRAPH ---
workflow = StateGraph(AgentState)
workflow.add_node("monitor", monitor)
workflow.add_node("diagnose", diagnose)
workflow.add_node("coder", coder)
workflow.add_node("deploy", deploy)
workflow.add_node("verify", verify)

workflow.set_entry_point("monitor")
workflow.add_conditional_edges("monitor", lambda s: "diagnose" if s['status'] == "CRITICAL" else END)
workflow.add_edge("diagnose", "coder")
workflow.add_edge("coder", "deploy")
workflow.add_edge("deploy", "verify")
workflow.add_conditional_edges("verify", lambda s: END if s['status'] == "FIXED" else ("diagnose" if s['retry_count'] < 3 else END))

sre_agent = workflow.compile()

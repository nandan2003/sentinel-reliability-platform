import sys
import os
import subprocess
import time
from config import Config
from tests.chaos.chaos_monkey import trigger_crash

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from src.core.agent_workflow import sre_agent

def setup_environment():
    print("⚙️  Deploying Enterprise Target Service...")
    subprocess.run(["docker", "build", "-t", Config.IMAGE_NAME, "./target_service"], stdout=subprocess.DEVNULL)
    subprocess.run(["docker", "rm", "-f", Config.CONTAINER_NAME], stderr=subprocess.DEVNULL)
    subprocess.run([
        "docker", "run", "-d", "--name", Config.CONTAINER_NAME,
        "-p", f"{Config.HOST_PORT}:{Config.CONTAINER_PORT}", Config.IMAGE_NAME
    ], stdout=subprocess.DEVNULL)
    time.sleep(3)

if __name__ == "__main__":
    Config.validate()
    setup_environment()
    trigger_crash()
    
    print("\n🤖 SENTINEL PLATFORM ACTIVATING...")
    initial_state = {
        "container_name": Config.CONTAINER_NAME,
        "target_url": f"http://localhost:{Config.HOST_PORT}/billing/invoice",
        "retry_count": 0,
        "error_logs": "", "diagnosis": "", "status": "UNKNOWN"
    }
    
    # Run and capture result
    result = sre_agent.invoke(initial_state)
    
    print("\n" + "="*40)
    if result['status'] == "FIXED":
        print("🏆 MISSION COMPLETE: SYSTEM RESTORED")
    else:
        print("❌ MISSION FAILED: REQUIRES HUMAN INTERVENTION")
    print("="*40)

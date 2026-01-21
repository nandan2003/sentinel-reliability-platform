import sys
import os
import requests
import time
import subprocess

# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config
from src.core.agent_workflow import sre_agent

def reset_docker():
    print("🧹 NUKING DOCKER...")
    subprocess.run("docker rm -f $(docker ps -aq)", shell=True, stderr=subprocess.DEVNULL)

def deploy():
    print("⚙️  DEPLOYING TARGET SERVICE...")
    subprocess.run(["docker", "build", "-t", Config.IMAGE_NAME, "./target_service"], stdout=subprocess.DEVNULL)
    subprocess.run([
        "docker", "run", "-d", "--name", Config.CONTAINER_NAME,
        "-p", f"{Config.HOST_PORT}:{Config.CONTAINER_PORT}", Config.IMAGE_NAME
    ], stdout=subprocess.DEVNULL)
    time.sleep(4) # Wait for boot

def run_test(name, endpoint, payload, expected_status):
    print(f"\n⚔️  TEST CASE: {name}")
    url = f"http://localhost:{Config.HOST_PORT}{endpoint}"
    
    # 1. Trigger Crash
    print(f"   💥 Attacking {url}...")
    try:
        requests.post(url if 'POST' in name else url, json=payload, timeout=2)
    except:
        pass # Expected crash

    # 2. Run Agent
    print(f"   🤖 Agent Activating...")
    state = {
        "container_name": Config.CONTAINER_NAME,
        "target_url": url,
        "retry_count": 0,
        "error_logs": "", "diagnosis": "", "status": "UNKNOWN"
    }
    result = sre_agent.invoke(state)

    # 3. Verify
    if result['status'] == "FIXED":
        print(f"   ✅ PASS: Agent fixed {name}")
        return True
    else:
        print(f"   ❌ FAIL: Agent could not fix {name}")
        return False

if __name__ == "__main__":
    Config.validate()
    reset_docker()
    deploy()

    # TEST 1: INVENTORY BUG (Logic Error - Missing ID)
    # The consolidated app throws ValueError if item_id is missing
    # We send an empty query to trigger it
    pass1 = run_test(
        "Inventory Logic Crash", 
        "/inventory/check?item=", 
        {}, 
        400
    )

    # TEST 2: BILLING BUG (Type Error - String Math)
    pass2 = run_test(
        "Billing Type Crash", 
        "/billing/invoice", 
        {"price": 100, "tax": "0.2"}, 
        200
    )

    print("\n" + "="*30)
    if pass1 and pass2:
        print("🏆 GRANDMASTER VERDICT: 100% ROBUST")
        print("The Agent fixed logic errors AND type errors in one session.")
    else:
        print("⚠️  VERDICT: PARTIALLY ROBUST")
    print("="*30)

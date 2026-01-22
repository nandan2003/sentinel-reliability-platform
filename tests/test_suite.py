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
    print("🧹 NUKING TARGET SERVICE...")
    # Only restart the target, don't kill the agent
    subprocess.run("docker restart sentinel-target-service", shell=True, stdout=subprocess.DEVNULL)
    time.sleep(5) # Give it time to boot

def run_test(name, endpoint, payload, expected_status):
    print(f"\n⚔️  TEST CASE: {name}")
    # INTERNAL DOCKER URL - NO LOCALHOST
    url = f"http://sentinel-target-service:5000{endpoint}"
    
    # 1. Trigger Crash
    print(f"   💥 Attacking {url}...")
    try:
        requests.post(url if 'POST' in name else url, json=payload, timeout=2)
    except:
        pass # Expected crash

    # 2. Run Agent
    print(f"   🤖 Agent Activating...")
    state = {
        "container_name": "sentinel-target-service",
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
    reset_docker()

    # TEST 1: INVENTORY BUG
    pass1 = run_test(
        "Inventory Logic Crash", 
        "/inventory/check?item=", 
        {}, 
        400
    )

    # TEST 2: BILLING BUG
    pass2 = run_test(
        "Billing Type Crash", 
        "/billing/invoice", 
        {"price": 100, "tax": "0.2"}, 
        200
    )

    print("\n" + "="*30)
    if pass1 and pass2:
        print("🏆 GRANDMASTER VERDICT: 100% ROBUST")
    else:
        print("⚠️  VERDICT: PARTIALLY ROBUST")
    print("="*30)

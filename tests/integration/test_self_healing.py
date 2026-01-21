import unittest
import requests
import time
import subprocess
from config import Config
from src.core.agent_workflow import sre_agent

class TestSentinelPlatform(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Runs once before all tests: Deploys the container."""
        print("\n🐳 SETUP: Deploying Target Service...")
        subprocess.run(["docker", "build", "-t", Config.IMAGE_NAME, "./target_service"], stdout=subprocess.DEVNULL)
        subprocess.run(["docker", "rm", "-f", Config.CONTAINER_NAME], stderr=subprocess.DEVNULL)
        subprocess.run([
            "docker", "run", "-d", "--name", Config.CONTAINER_NAME,
            "-p", f"{Config.HOST_PORT}:{Config.CONTAINER_PORT}", Config.IMAGE_NAME
        ], stdout=subprocess.DEVNULL)
        time.sleep(3)

    def test_auth_crash_recovery(self):
        """
        Scenario: 
        1. Trigger a crash in the Auth module (KeyError).
        2. Verify 500 Error.
        3. Run Sentinel Agent.
        4. Verify Agent fixes it (200/400 Response).
        """
        url = f"http://localhost:{Config.HOST_PORT}/auth/login"
        
        # 1. Trigger Crash (Missing 'username')
        print(f"\n🧪 TEST: Triggering Crash on {url}...")
        try:
            requests.post(url, json={"password": "123"}, timeout=1)
        except: pass # Expected crash
        
        # 2. Run Agent
        print("🤖 ACTIVATING AGENT...")
        initial_state = {
            "container_name": Config.CONTAINER_NAME,
            "target_url": url,
            "retry_count": 0,
            "error_logs": "", "diagnosis": "", "status": "UNKNOWN"
        }
        final_state = sre_agent.invoke(initial_state)
        
        # 3. Assertions
        self.assertEqual(final_state['status'], "FIXED", "Agent failed to fix the service")
        
        # 4. Verification Request (Should be handled gracefully now)
        print("✅ VERIFYING FIX...")
        response = requests.post(url, json={"password": "123"})
        self.assertIn(response.status_code, [400, 401], "Service should handle error gracefully, not crash (500)")

    @classmethod
    def tearDownClass(cls):
        """Cleanup after tests."""
        print("\n🧹 CLEANUP: Removing container...")
        subprocess.run(["docker", "rm", "-f", Config.CONTAINER_NAME], stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    unittest.main()

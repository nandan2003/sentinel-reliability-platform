import requests
import time
from config import Config

def trigger_crash():
    print("💥 CHAOS MONKEY: attacking /billing/invoice endpoint...")
    url = f"http://localhost:{Config.HOST_PORT}/billing/invoice"
    
    # Payload: 'tax' is a string ("0.2"), which causes TypeError in Python math
    bad_payload = {"price": 100, "tax": "0.2"} 
    
    try:
        requests.post(url, json=bad_payload, timeout=1)
    except:
        pass # Expected to crash/disconnect
    time.sleep(1)

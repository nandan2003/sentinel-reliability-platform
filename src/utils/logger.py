import logging
import json
import datetime

# Configure concise, structured logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("Sentinel")

def log_event(event_type: str, details: dict):
    """Emits a JSON-structured log for observability platforms."""
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "event": event_type.upper(),
        "data": details
    }
    # Using emojis for the CLI demo, but in prod this would be raw JSON
    icon_map = {
        "INCIDENT_DETECTED": "🚨",
        "DIAGNOSIS_COMPLETE": "🧠",
        "PATCH_GENERATED": "👨‍💻",
        "DEPLOYMENT_SUCCESS": "🚀",
        "SYSTEM_HEALTHY": "✅"
    }
    icon = icon_map.get(event_type.upper(), "ℹ️")
    print(f"{icon} [{event_type.upper()}] {json.dumps(details)}")

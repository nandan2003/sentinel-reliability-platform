#!/bin/bash
echo "👀 Sentinel Watchdog Active. Waiting for crashes..."
while true; do
    # Check logs for "500" error in the last 2 seconds
    if docker logs --since 2s sentinel-target-service 2>&1 | grep -q "500"; then
        echo " "
        echo "🚨 CRASH DETECTED! Waking up Agent..."

        # Run the Agent
        docker exec sentinel-agent python -c "
from src.core.agent_workflow import sre_agent
state = {
    'container_name': 'sentinel-target-service',
    'target_url': 'http://sentinel-target-service:5000/math/roi',
    'retry_count': 0, 'error_logs': '', 'diagnosis': '', 'status': 'UNKNOWN'
}
sre_agent.invoke(state)
"
        echo "✅ Fix Deployed. Waiting for system to stabilize..."
        sleep 5
        echo "👀 Watchdog Resumed."
    fi
    sleep 2
done
 

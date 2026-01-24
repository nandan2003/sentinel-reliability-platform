# Sentinel Platform

The Sentinel Platform is an autonomous, AI-driven solution designed to ensure reliability for software services. It acts as an AI Site Reliability Engineer (SRE), monitoring applications, diagnosing failures, and implementing code-level fixes automatically, without human intervention. By simulating failures and then autonomously healing the system, it creates a more resilient and self-healing infrastructure.

## Why Sentinel?

In modern, complex software environments, failures are inevitable. Traditional monitoring systems alert a human, who then must diagnose and resolve the issue. This process can be slow and expensive.

Sentinel reimagines this workflow by creating an autonomous agent that can reason about a system's health, understand the root cause of failures, and write code to fix them. It moves beyond simple dashboards and alerts to provide a closed-loop, self-healing system that keeps services online.

## How It Works

The platform is built around an AI agent that operates as a state machine. This "SRE Agent" follows a clear, orchestrated workflow to restore a service's health.

The repository includes a sample `target_service` (a simple Flask application with an intentional bug) to demonstrate the end-to-end healing process.

### The Self-Healing Workflow

1.  **Monitoring:** The agent continuously scans the target application's logs for tracebacks or error signals.
2.  **AI-Powered Diagnosis:** When an incident is detected, the agent feeds the error logs to a Large Language Model (LLM). It enriches this with context from a Retrieval-Augmented Generation (RAG) knowledge base to achieve a precise diagnosis of the root cause.
3.  **Autonomous Coding:** With a clear diagnosis, the agent instructs the LLM to generate a code patch to fix the underlying bug.
4.  **In-Place Deployment:** The agent injects the new, patched code directly into the running container and restarts the service.
5.  **Verification:** Finally, the agent runs an integration test to verify that the fix was successful and the service is fully operational.

This entire cycle happens in seconds, without any human in the loop.

### Architecture

-   **AI Agent (`src/core/agent_workflow.py`):** The core logic, built with `langgraph`, orchestrating the monitor-diagnose-code-deploy-verify loop.
-   **Adapters (`src/infra/`):** Modules for interacting with external systems like Docker and LLMs.
-   **Knowledge Base (`src/knowledge/`):** A vector store used for RAG to provide relevant context for problem diagnosis.
-   **Chaos Engineering (`tests/chaos/`):** The system intentionally triggers a crash in the target service to demonstrate its self-healing capabilities.

In a production scenario, Sentinel is designed to run as a **Kubernetes DaemonSet**, allowing an agent to run on every node in a cluster and monitor neighboring application pods.

## Getting Started

The project uses Docker to containerize the target service and its dependencies.

1.  **Prerequisites:**
    *   Docker installed and running.
    *   Python 3.8+
    *   OpenAI API Key set as an environment variable (`OPENAI_API_KEY`).

2.  **Installation:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Demonstration:**
    ```bash
    python main.py
    ```

This command will:
1.  Build and deploy the `target_service` in a Docker container.
2.  Intentionally crash the service.
3.  Activate the Sentinel agent to autonomously diagnose, patch, and restore the service.

You will see the agent's real-time logs as it works through the healing process.

## Upgrades: Sentinel V2

While V1 demonstrates the power of autonomous hot-patching ("The Paramedic"), V2 is currently being designed to align with enterprise GitOps workflows ("The Engineer"). The goal is to move from reactive fixes to proactive, verified deployments.

### Upcoming Architecture Shifts:
* **From Hot-Patching to GitOps:** Instead of injecting code directly into running containers, the agent will reproduce the bug locally, push a fix to a new branch, and **open a Pull Request (PR)** on GitHub for human review.
* **Multi-Agent Swarm:** Splitting the single LangGraph loop into specialized roles:
    * `Triage`: Classifies severity (System Down vs. Minor Bug).
    * `Sherlock`: Read-only diagnosis using GraphRAG for dependency mapping.
    * `Warden`: A safety-critical agent that performs static analysis on generated code to prevent side effects before execution.
* **Sandboxed Verification:** Implementing **Docker-in-Docker** environments to reproduce bugs and verify fixes in complete isolation before they ever touch the production network.

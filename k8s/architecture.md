# Production Deployment Architecture

In a production environment (like Urumi's clusters), Sentinel is designed to run as a **Kubernetes DaemonSet**.

1.  **DaemonSet:** Ensures one instance of the Sentinel Agent runs on *every node* in the cluster.
2.  **HostPath Volume:** Mounts the node's container runtime socket (Docker/Containerd) so the agent can monitor neighboring pods.
3.  **RBAC:** ServiceAccount with permissions to `patch` and `restart` deployments.

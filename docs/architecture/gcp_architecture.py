"""Reference Google Cloud deployment for the Multi-Agent Trip Planning System.

The repository itself runs locally with `adk web` and a Gemini API key; this
diagram shows the *reference* deployment on Google Cloud (not deployed as-is).

Render from the repo root:
    python docs/architecture/gcp_architecture.py
"""

from diagrams import Cluster, Diagram, Edge
from diagrams.gcp.compute import Run
from diagrams.gcp.database import SQL
from diagrams.gcp.devtools import Build, ContainerRegistry
from diagrams.gcp.ml import VertexAI
from diagrams.gcp.operations import Logging, Monitoring
from diagrams.gcp.security import IAP, Iam, SecretManager
from diagrams.onprem.client import Users
from diagrams.onprem.vcs import Github
from diagrams.programming.language import Python

graph_attr = {"fontsize": "20", "bgcolor": "white", "pad": "0.5"}

with Diagram(
    "Multi-Agent Trip Planner — Google Cloud Architecture (Reference Deployment)",
    filename="docs/architecture/gcp_architecture",
    outformat="png",
    show=False,
    direction="LR",
    graph_attr=graph_attr,
):
    users = Users("Travellers /\nADK web UI")
    repo = Github("GitHub repo")

    with Cluster("Google Cloud Project"):
        with Cluster("Edge & Identity"):
            iap = IAP("Identity-Aware\nProxy")

        with Cluster("Agent Runtime"):
            run = Run("Cloud Run\nADK api_server")
            with Cluster("ADK workflows (root_agent)"):
                workflows = Python("simple / dispatcher /\nparallel / self_critic")

        with Cluster("AI"):
            gemini = VertexAI("Vertex AI\nGemini 2.0 Flash")

        with Cluster("State"):
            sessions = SQL("Cloud SQL\nADK session store")

        with Cluster("Security"):
            secrets = SecretManager("Secret Manager")
            sa = Iam("Least-privilege\nservice account")

        with Cluster("CI/CD"):
            build = Build("Cloud Build")
            registry = ContainerRegistry("Artifact\nRegistry")

        with Cluster("Observability"):
            logging = Logging("Cloud Logging\n& Trace")
            monitoring = Monitoring("Cloud\nMonitoring")

    users >> Edge(label="HTTPS trip request") >> iap >> run
    run >> Edge(label="selects agent") >> workflows
    workflows >> Edge(label="LLM calls (ADC)") >> gemini
    workflows >> Edge(label="session state", style="dashed") >> sessions
    secrets >> Edge(style="dotted") >> run
    sa >> Edge(style="dotted", label="runs as") >> run
    repo >> Edge(label="push") >> build >> Edge(label="image") >> registry >> Edge(label="deploy") >> run
    run >> Edge(style="dashed", label="logs / traces") >> logging
    logging >> monitoring

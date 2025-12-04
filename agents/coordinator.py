from __future__ import annotations

from .base_agent import Message
from .data_agent import DataLoaderAgent
from .analysis_agent import AnalysisAgent
from .insight_agent import InsightAgent


class Coordinator:
    """
    Orchestrator / Manager agent:
    - Coordinates the pipeline between agents
    - Represents the multi-agent workflow as a whole
    """

    def __init__(self) -> None:
        self.data_agent = DataLoaderAgent()
        self.analysis_agent = AnalysisAgent()
        self.insight_agent = InsightAgent()

    def run_pipeline(self, file_path: str) -> None:
        print("=" * 80)
        print("MULTI-AGENT EXPENSE ANALYZER")
        print("=" * 80)
        print(f"Archivo de entrada: {file_path}")
        print()

        # Step 1: User -> DataLoaderAgent
        msg = Message(
            sender="User",
            recipient="DataLoaderAgent",
            payload={"file_path": file_path},
        )
        msg = self.data_agent.handle(msg)

        # Step 2: DataLoaderAgent -> AnalysisAgent
        msg = self.analysis_agent.handle(msg)

        # Step 3: AnalysisAgent -> InsightAgent
        msg = self.insight_agent.handle(msg)

        # Step 4: InsightAgent -> User (through Coordinator)
        insights = msg.payload["insights"]
        analysis = msg.payload["analysis"]

        print()
        print("-" * 80)
        print("INSIGHTS GENERADOS POR LOS AGENTES")
        print("-" * 80)
        for i, line in enumerate(insights, start=1):
            print(f"{i}. {line}")

        print()
        print("-" * 80)
        print("RESUMEN NUMÉRICO (para referencia rápida)")
        print("-" * 80)
        print(f"Total gastado: {analysis['total_spent']:.2f}")
        print("Gasto por categoría:")
        for cat, val in analysis["by_category"].items():
            print(f"  - {cat}: {val:.2f}")

        print()
        print("Flujo de agentes ejecutado en este orden:")
        print("User -> DataLoaderAgent -> AnalysisAgent -> InsightAgent -> User")
        print("=" * 80)

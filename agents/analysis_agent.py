from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from .base_agent import Agent, Message


class AnalysisAgent(Agent):
    """
    Agent responsible for numeric analysis:
    - Total spent
    - Spend by category
    - Monthly trend
    - Simple anomaly detection
    - Top N expenses
    """

    def __init__(self) -> None:
        super().__init__(name="AnalysisAgent")

    def handle(self, message: Message) -> Message:
        df: pd.DataFrame = message.payload["dataframe"]
        meta: Dict[str, Any] = message.payload["meta"]

        self.log("Running numeric analysis...")

        total_spent: float = float(df["amount"].sum())

        by_category = (
            df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        monthly_trend = (
            df.set_index("date")
            .resample("ME")["amount"]
            .sum()
        )


        mean = float(df["amount"].mean())
        std = float(df["amount"].std(ddof=0))
        threshold = mean + 2 * std if std > 0 else None

        if threshold is not None:
            anomalies_df = df[df["amount"] > threshold]
        else:
            anomalies_df = df.iloc[0:0]

        top_expenses = df.sort_values("amount", ascending=False).head(5)

        self.log(f"Total spent: {total_spent:.2f}")
        self.log(f"Categories analyzed: {len(by_category)}")
        self.log(f"Monthly points: {len(monthly_trend)}")

        analysis: Dict[str, Any] = {
            "total_spent": total_spent,
            "by_category": by_category.to_dict(),
            "monthly_trend": {
                d.strftime("%Y-%m"): float(v) for d, v in monthly_trend.items()
            },
            "mean": mean,
            "std": std,
            "threshold": float(threshold) if threshold is not None else None,
            "anomalies": anomalies_df.to_dict(orient="records"),
            "top_expenses": top_expenses.to_dict(orient="records"),
            "meta": meta,
        }

        return Message(
            sender=self.name,
            recipient="InsightAgent",
            payload=analysis,
        )

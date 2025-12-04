from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from .base_agent import Agent, Message


class DataLoaderAgent(Agent):
    """
    Agent responsible for:
    - Loading the CSV file
    - Basic validation
    - Returning a clean pandas DataFrame + metadata
    """

    def __init__(self) -> None:
        super().__init__(name="DataLoaderAgent")

    def handle(self, message: Message) -> Message:
        self.log("Starting data loading...")
        file_path = message.payload.get("file_path")
        if not file_path:
            raise ValueError("No 'file_path' provided to DataLoaderAgent")

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")

        df = pd.read_csv(path)

        required_cols = {"date", "category", "description", "amount"}
        if not required_cols.issubset(df.columns):
            missing = required_cols - set(df.columns)
            raise ValueError(f"Missing required columns in CSV: {missing}")

        df["date"] = pd.to_datetime(df["date"])
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df = df.dropna(subset=["amount"])

        self.log(f"Loaded {len(df)} rows from {path.name}")

        payload: Dict[str, Any] = {
            "dataframe": df,
            "meta": {
                "rows": int(len(df)),
                "file_name": path.name,
                "categories": sorted(df["category"].unique().tolist()),
                "date_range": (
                    df["date"].min().strftime("%Y-%m-%d"),
                    df["date"].max().strftime("%Y-%m-%d"),
                ),
            },
        }

        return Message(
            sender=self.name,
            recipient="AnalysisAgent",
            payload=payload,
        )

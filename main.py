from __future__ import annotations

import argparse
from pathlib import Path

from agents.coordinator import Coordinator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Multi-agent expense analyzer (demo de Agentic AI sin infra complicada)."
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="data/sample_expenses.csv",
        help="Ruta al archivo CSV de gastos (por defecto: data/sample_expenses.csv)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    file_path = args.file

    path = Path(file_path)
    if not path.exists():
        print(f"ERROR: el archivo '{file_path}' no existe.")
        print("Asegúrate de haber creado el archivo o usa la ruta correcta.")
        return

    coordinator = Coordinator()
    coordinator.run_pipeline(file_path=file_path)


if __name__ == "__main__":
    main()

from __future__ import annotations

from typing import Any, Dict, List

from .base_agent import Agent, Message


class InsightAgent(Agent):
    """
    Agent responsible for:
    - Transforming numeric analysis into human-readable insights.
    """

    def __init__(self) -> None:
        super().__init__(name="InsightAgent")

    def handle(self, message: Message) -> Message:
        self.log("Generating insights...")
        a: Dict[str, Any] = message.payload
        insights: List[str] = []

        total: float = a["total_spent"]
        meta: Dict[str, Any] = a["meta"]

        insights.append(
            f"Entre {meta['date_range'][0]} y {meta['date_range'][1]} gastaste un total de {total:.2f} unidades monetarias en {len(meta['categories'])} categorías."
        )

        by_cat: Dict[str, float] = a["by_category"]
        if by_cat:
            sorted_cats = sorted(by_cat.items(), key=lambda x: x[1], reverse=True)
            main_cat, main_val = sorted_cats[0]
            share = main_val / total if total > 0 else 0.0
            insights.append(
                f"La categoría principal de gasto es '{main_cat}' con {main_val:.2f}, que representa aproximadamente el {share*100:.1f}% del total."
            )
            others = sorted_cats[1:3]
            if others:
                txt = ", ".join(f"'{c}' ({v:.2f})" for c, v in others)
                insights.append(
                    f"Otras categorías relevantes son: {txt}."
                )

            if share > 0.4:
                insights.append(
                    f"Recomendación: intenta reducir ligeramente la categoría '{main_cat}' para balancear mejor tus gastos."
                )

        anomalies = a["anomalies"]
        if anomalies:
            insights.append(
                f"Se detectaron {len(anomalies)} gastos atípicos (por encima de media + 2*desviación estándar). Revisa estos movimientos:"
            )
            for row in anomalies[:3]:
                insights.append(
                    f"- {row['date']} | {row['category']} | {row['description']} | {row['amount']:.2f}"
                )

        monthly = a["monthly_trend"]
        if len(monthly) >= 2:
            months_sorted = sorted(monthly.items())
            first_month, first_val = months_sorted[0]
            last_month, last_val = months_sorted[-1]
            diff = last_val - first_val
            direction = "aumentaron" if diff > 0 else "disminuyeron"
            insights.append(
                f"Tus gastos mensuales {direction} de {first_val:.2f} en {first_month} a {last_val:.2f} en {last_month} (diferencia: {diff:.2f})."
            )

        if not insights:
            insights.append("No se encontraron insights significativos en los datos proporcionados.")

        return Message(
            sender=self.name,
            recipient="Coordinator",
            payload={
                "insights": insights,
                "analysis": a,
            },
        )

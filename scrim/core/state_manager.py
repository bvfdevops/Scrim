"""Gestiona el estado global del asistente (idle, escuchando, pensando, hablando).

Única fuente de verdad del estado. La UI y el motor lo consultan/actualizan.

ESQUELETO DE DISEÑO — sin implementación todavía.
"""

from __future__ import annotations

from scrim.core.models import AssistantState


class StateManager:
    def get(self) -> AssistantState:
        raise NotImplementedError

    def set(self, state: AssistantState) -> None:
        raise NotImplementedError

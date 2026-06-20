"""Orquestador principal. Conecta entrada -> decisión -> respuesta.

Depende SOLO de interfaces (contracts.py), nunca de implementaciones concretas.
Recibe todo por inyección de dependencias desde main.py.

Flujo:
    1. Recibe un Transcript (del STT).
    2. Decide si es un comando (CommandRouter) o conversación (IChatProvider).
    3. Obtiene un CanonicalResponse.
    4. Lo entrega al ResponsePipeline, que separa canal pantalla y canal voz.

ESQUELETO DE DISEÑO — sin implementación todavía.
"""

from __future__ import annotations

from scrim.core.contracts import IChatProvider
from scrim.core.event_system import EventSystem
from scrim.core.models import Transcript
from scrim.core.state_manager import StateManager
from scrim.pipelines.response_pipeline import ResponsePipeline


class AssistantEngine:
    def __init__(
        self,
        chat: IChatProvider,
        pipeline: ResponsePipeline,
        events: EventSystem,
        state: StateManager,
        # commands: CommandRouter,  # se inyecta en Fase 3
    ) -> None:
        self._chat = chat
        self._pipeline = pipeline
        self._events = events
        self._state = state

    def handle(self, transcript: Transcript) -> None:
        """Procesa una entrada del usuario de principio a fin."""
        raise NotImplementedError

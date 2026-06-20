"""Bus de eventos pub/sub. Desacopla los módulos entre sí.

Los módulos publican eventos (p.ej. "transcript_ready", "response_ready") y se
suscriben a ellos, sin conocerse mutuamente. Reemplazar un módulo no afecta al resto.

ESQUELETO DE DISEÑO — sin implementación todavía.
"""

from __future__ import annotations

from typing import Callable


class EventSystem:
    def subscribe(self, event: str, handler: Callable) -> None:
        """Registra un handler para un tipo de evento."""
        raise NotImplementedError

    def publish(self, event: str, payload: object) -> None:
        """Emite un evento a todos sus suscriptores."""
        raise NotImplementedError

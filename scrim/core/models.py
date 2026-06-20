"""Modelos de datos que cruzan entre módulos.

Son objetos planos (sin lógica) que viajan por el EventSystem. Mantenerlos
aquí evita que los módulos dependan entre sí: todos dependen solo de estos tipos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AssistantState(Enum):
    """Estado global del asistente (lo gestiona StateManager)."""

    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"


@dataclass
class Transcript:
    """Resultado del STT: lo que el usuario dijo."""

    text: str
    lang: str  # idioma de ENTRADA detectado/configurado, p.ej. "es"
    confidence: float = 1.0


@dataclass
class CanonicalResponse:
    """Respuesta base producida por la IA o por un comando.

    NO es el texto en pantalla ni el texto de voz: es la fuente desde la cual
    DisplayRenderer y VoiceRenderer generan, cada uno por su lado, su salida.
    """

    text: str
    lang: str  # idioma del texto canónico, p.ej. "es"
    meta: dict[str, Any] = field(default_factory=dict)  # intención, tono, acción...


@dataclass
class SearchResult:
    """Un resultado de búsqueda web (para dar datos verídicos a la IA)."""

    title: str
    snippet: str
    url: str


@dataclass
class RenderedText:
    """Texto ya traducido/estilizado para un canal concreto (pantalla o voz)."""

    text: str
    lang: str

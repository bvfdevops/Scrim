"""Contratos (interfaces) de SCRIM — el núcleo depende SOLO de esto.

Se usan `typing.Protocol` para no imponer herencia: cualquier clase que cumpla
la firma sirve. Las implementaciones concretas viven en otros paquetes
(ai/, speech/, voice/, commands/, plugins/) y se inyectan en `main.py`.

Aún no hay lógica: solo firmas. Esto es el diseño, no la implementación.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from scrim.core.models import (
    CanonicalResponse,
    RenderedText,
    SearchResult,
    Transcript,
)


# ---------------------------------------------------------------------------
# Entrada de voz
# ---------------------------------------------------------------------------
@runtime_checkable
class ISpeechToText(Protocol):
    """Audio del micrófono -> texto transcrito con su idioma."""

    def transcribe(self, audio: bytes) -> Transcript: ...


# ---------------------------------------------------------------------------
# Inteligencia artificial (proveedor sin decidir aún)
# ---------------------------------------------------------------------------
@runtime_checkable
class IChatProvider(Protocol):
    """Mensaje del usuario -> respuesta canónica de la IA.

    No necesita ser un modelo avanzado, pero SÍ debe soportar *tool calling*:
    ante cada petición decide entre responder directamente, llamar a
    ISearchProvider (buscar en internet) o ejecutar un ICommand.
    Las herramientas disponibles se le inyectan al construirlo.
    """

    def respond(self, message: Transcript) -> CanonicalResponse: ...


@runtime_checkable
class ISearchProvider(Protocol):
    """Búsqueda en internet para obtener datos verídicos y actuales.

    Es independiente del proveedor de IA: el modelo decide *cuándo* buscar
    (vía tool calling) y este proveedor ejecuta la búsqueda real.
    Implementaciones futuras: DuckDuckGo, Tavily, Brave, SearXNG...
    """

    def search(self, query: str, max_results: int = 5) -> list[SearchResult]: ...


@runtime_checkable
class ITranslationProvider(Protocol):
    """Traduce un texto a un idioma destino. Lo usan los renderers, cada uno
    con su propio idioma, para mantener independientes pantalla y voz."""

    def translate(self, text: str, source_lang: str, target_lang: str) -> str: ...


@runtime_checkable
class IMemoryProvider(Protocol):
    """Memoria persistente entre sesiones (Fase 6)."""

    def remember(self, key: str, value: str) -> None: ...

    def recall(self, key: str) -> str | None: ...


# ---------------------------------------------------------------------------
# Salida de voz
# ---------------------------------------------------------------------------
@runtime_checkable
class ITextToSpeech(Protocol):
    """Texto + idioma -> audio sintetizado."""

    def synthesize(self, text: RenderedText, voice: str) -> bytes: ...


# ---------------------------------------------------------------------------
# Comandos locales (Fase 3)
# ---------------------------------------------------------------------------
@runtime_checkable
class ICommand(Protocol):
    """Una acción local ejecutable (abrir app, web, sistema...)."""

    name: str

    def matches(self, transcript: Transcript) -> bool: ...

    def execute(self, transcript: Transcript) -> CanonicalResponse: ...


# ---------------------------------------------------------------------------
# Plugins (Fase 9)
# ---------------------------------------------------------------------------
@runtime_checkable
class IPlugin(Protocol):
    """Extensión externa con sus propios comandos y configuración."""

    name: str

    def register(self) -> list[ICommand]: ...

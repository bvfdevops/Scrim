"""ResponsePipeline — el corazón de la separación texto-pantalla / texto-voz.

Recibe UN CanonicalResponse y produce DOS salidas independientes:

    canal PANTALLA:  CanonicalResponse --translate(display_lang)--> SubtitleWindow
    canal VOZ:       CanonicalResponse --translate(voice_lang)----> TTSProvider

Cada canal usa su propio idioma (de Config) y su propio ITranslationProvider.
Cambiar el idioma/voz de uno NO afecta al otro. Ese es el requisito clave.

ESQUELETO DE DISEÑO — sin implementación todavía.
"""

from __future__ import annotations

from scrim.core.contracts import ITextToSpeech, ITranslationProvider
from scrim.core.event_system import EventSystem
from scrim.core.models import CanonicalResponse


class ResponsePipeline:
    def __init__(
        self,
        display_translator: ITranslationProvider,
        voice_translator: ITranslationProvider,
        tts: ITextToSpeech,
        events: EventSystem,
        # config se inyecta para leer display_lang / voice_lang / voice_name
    ) -> None:
        self._display_translator = display_translator
        self._voice_translator = voice_translator
        self._tts = tts
        self._events = events

    def render_display(self, response: CanonicalResponse) -> None:
        """Genera el texto en pantalla en el idioma de display y lo publica."""
        raise NotImplementedError

    def render_voice(self, response: CanonicalResponse) -> None:
        """Genera el texto de voz (idioma independiente) y lo sintetiza."""
        raise NotImplementedError

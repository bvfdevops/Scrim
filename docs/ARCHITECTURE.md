# Arquitectura de SCRIM

> Documento de diseño. Define estructura, módulos, contratos (interfaces SOLID) y flujo de datos.
> **Aún no se programa lógica.** Aquí se decide *cómo* encaja todo antes de escribir implementaciones.

---

## 1. Idea central que gobierna el diseño

SCRIM separa **tres canales de idioma totalmente independientes**:

| Canal | Qué es | Ejemplo |
|-------|--------|---------|
| **Entrada** | Lo que el usuario habla (STT) | "Scrim, abre YouTube" (español) |
| **Pantalla** | Lo que se muestra como subtítulo | "Abriendo YouTube" (español) |
| **Voz** | Lo que se sintetiza en audio (TTS) | "YouTubeを開きます" (japonés) |

La consecuencia arquitectónica más importante:

> **La respuesta de la IA, el texto en pantalla y el texto de voz NO son el mismo dato.**
> La IA produce una *respuesta canónica*. A partir de ahí, dos pipelines independientes
> generan (a) el texto a mostrar y (b) el texto a pronunciar. Cada uno puede traducirse,
> reescribirse o cambiarse sin afectar al otro.

Esto permite que el usuario, en cualquier momento, cambie el idioma/estilo de la voz
sin tocar lo que ve en pantalla, y viceversa.

---

## 2. Flujo de datos (el corazón del sistema)

```
   Micrófono
      │  audio
      ▼
 ┌──────────┐   transcript (idioma de ENTRADA)
 │   STT    │──────────────────────────────────┐
 └──────────┘                                   │
                                                ▼
                                        ┌─────────────────┐
                                        │ AssistantEngine │  orquestador
                                        └─────────────────┘
                                          │            │
                          ¿es comando?    │            │  no es comando
                          ┌───────────────┘            └──────────────┐
                          ▼                                           ▼
                  ┌───────────────┐                          ┌─────────────────┐
                  │ CommandRouter │                          │  ChatProvider   │ (IA)
                  └───────────────┘                          └─────────────────┘
                          │                                           │
                          │  resultado de acción                     │  RespuestaCanónica
                          └─────────────────┬─────────────────────────┘
                                            ▼
                                  ┌───────────────────┐
                                  │  ResponsePipeline │   << SEPARACIÓN clave >>
                                  └───────────────────┘
                                     │               │
                  canal PANTALLA     │               │   canal VOZ  (independiente)
                                     ▼               ▼
                          ┌──────────────────┐  ┌──────────────────┐
                          │ DisplayRenderer  │  │  VoiceRenderer   │
                          │ (traduce→idioma  │  │ (traduce→idioma  │
                          │  de pantalla)    │  │  de voz)         │
                          └──────────────────┘  └──────────────────┘
                                     │               │
                                     ▼               ▼
                          ┌──────────────────┐  ┌──────────────────┐
                          │ SubtitleWindow   │  │   TTSProvider    │
                          │  (texto en UI)   │  │  (audio salida)  │
                          └──────────────────┘  └──────────────────┘
```

Todo lo que cruza entre módulos viaja como **eventos** a través del `EventSystem`,
no como llamadas directas. Así un módulo puede reemplazarse sin que los demás se enteren.

### RespuestaCanónica
Objeto que produce la capa de IA (o el resultado de un comando). Contiene:
- `text`: texto base en un idioma canónico (configurable; por defecto el de entrada).
- `lang`: idioma de ese texto.
- `meta`: intención, emoción/tono sugerido, acción ejecutada, etc.

`DisplayRenderer` y `VoiceRenderer` consumen el **mismo** `RespuestaCanónica` y cada uno
decide su propio idioma/estilo de salida. Ahí está la independencia.

---

## 3. Principios aplicados (SOLID)

- **S — Responsabilidad única:** STT solo transcribe, TTS solo sintetiza, ChatProvider solo conversa, el pipeline solo orquesta el render. Ningún módulo hace dos trabajos.
- **O — Abierto/Cerrado:** se añaden proveedores (Edge TTS → Piper, OpenAI → Claude, plugins) implementando una interfaz, **sin** tocar el núcleo.
- **L — Sustitución de Liskov:** cualquier `ITextToSpeech` es intercambiable; el motor no sabe cuál usa.
- **I — Segregación de interfaces:** contratos pequeños y específicos (`IChatProvider`, `ITranslationProvider`, `IMemoryProvider` separados, no un "IA todo en uno").
- **D — Inversión de dependencias:** el núcleo depende de **interfaces** (`core/contracts.py`), nunca de implementaciones concretas. Las concretas se inyectan al arrancar.

**Regla de oro:** el directorio `core/` no importa nada de `ai/`, `voice/`, `speech/`, `ui/`...
Solo conoce interfaces. Las implementaciones se conectan mediante inyección de dependencias
en el arranque (`main.py` / `composition root`).

---

## 4. Estructura de carpetas

```
Scrim/
├── docs/
│   └── ARCHITECTURE.md          # este documento
├── scrim/
│   ├── core/                    # NÚCLEO — solo interfaces y orquestación
│   │   ├── contracts.py         # todas las interfaces (Protocols / ABCs)
│   │   ├── models.py            # RespuestaCanónica, Transcript, eventos...
│   │   ├── event_system.py      # bus de eventos pub/sub
│   │   ├── state_manager.py     # estado global (escuchando, idle, etc.)
│   │   └── assistant_engine.py  # orquestador principal
│   │
│   ├── pipelines/
│   │   └── response_pipeline.py # separa canal pantalla / canal voz
│   │
│   ├── ai/                      # implementaciones de IA (intercambiables)
│   │   ├── providers/           # openai, claude, ollama... (se decide después)
│   │   ├── memory_provider.py
│   │   └── translation_provider.py
│   │
│   ├── speech/                  # entrada de voz
│   │   ├── stt.py               # captura + Faster-Whisper
│   │   └── wake_word.py         # "Oye Scrim" (Fase 2)
│   │
│   ├── voice/                   # salida de voz
│   │   └── providers/           # edge_tts, piper...
│   │
│   ├── commands/                # comandos locales (Fase 3)
│   │   ├── registry.py
│   │   └── builtin/             # browser, app, system
│   │
│   ├── ui/                      # PySide6
│   │   ├── main_window.py
│   │   ├── subtitle_window.py
│   │   ├── settings_panel.py
│   │   └── theme_editor.py
│   │
│   ├── storage/
│   │   ├── database.py          # SQLite
│   │   └── config.py            # configuración (idiomas, voz, tema)
│   │
│   ├── plugins/                 # Fase 9
│   │   ├── plugin_base.py
│   │   └── plugin_manager.py
│   │
│   └── main.py                  # composition root: arma e inyecta todo
│
├── config/
│   └── default_config.yaml
├── requirements.txt
└── README.md
```

---

## 5. Contratos principales (interfaces)

Definidos en `scrim/core/contracts.py`. El núcleo depende **solo** de estos.

| Interfaz | Responsabilidad | Implementaciones futuras |
|----------|-----------------|--------------------------|
| `ISpeechToText` | audio → texto + idioma | FasterWhisperSTT |
| `IChatProvider` | mensaje → RespuestaCanónica (con tool calling) | OpenAI / Claude / Ollama |
| `ISearchProvider` | consulta → resultados web verídicos | DuckDuckGo / Tavily / Brave |
| `ITranslationProvider` | texto + idioma destino → texto | IA misma / Google / DeepL |
| `ITextToSpeech` | texto + idioma → audio | EdgeTTS / Piper |
| `IMemoryProvider` | guardar/recuperar memoria | SQLite |
| `ICommand` | ejecutar una acción local | abrir app, web, sistema |
| `IPlugin` | extensión externa | Spotify, Discord, OBS |

Cada canal de render (`DisplayRenderer`, `VoiceRenderer`) usa **su propio**
`ITranslationProvider`/idioma configurado, lo que materializa la independencia
texto-pantalla vs texto-voz.

---

## 6. Configuración (lo que el usuario podrá cambiar en caliente)

Un único objeto `Config` (en `storage/config.py`) con secciones independientes:

```yaml
languages:
  input:   es      # idioma que se espera escuchar
  display: es      # idioma del subtítulo en pantalla
  voice:   ja      # idioma de la voz sintetizada
ai:
  provider: null   # se decide después (interfaz lista, sin atar proveedor)
voice:
  provider: edge
  name: ja-JP-NanamiNeural   # voz femenina japonesa
display:
  font_size, colors, opacity, position   # Fase 4
personality: formal          # Fase 5
```

Cambiar `languages.voice` de `ja` a otro idioma **no toca** `languages.display`.
Ese es el requisito que pediste: la voz va por separado del texto.

---

## 7. Mapa de fases → módulos

| Fase | Módulos que se activan |
|------|------------------------|
| 1 · MVP | `core`, `pipelines`, `speech/stt`, `ai/providers`, `voice/edge`, `ui/main+subtitle`, `storage` |
| 2 · Wake word | `speech/wake_word`, `state_manager` |
| 3 · Comandos | `commands/*` |
| 4 · Config visual | `ui/settings_panel`, `storage/config` |
| 5 · Personalidades | capa de estilo en `ResponsePipeline` |
| 6 · Memoria | `ai/memory_provider`, `storage/database` |
| 7 · Automatizaciones | `commands` compuestos |
| 8 · Temas | `ui/theme_editor` |
| 9 · Plugins | `plugins/*` |
| 10 · Traducción/subtítulos | `ai/translation_provider`, `DisplayRenderer` |
| 11 · IA avanzada | nuevos `IChatProvider` |
| 12 · Profesional | sincronización, marketplace (fuera del núcleo) |

El núcleo no cambia entre fases: solo se conectan implementaciones nuevas a interfaces ya existentes.

---

## 8. Capacidad de la IA (decisión tomada)

La IA **no necesita ser avanzada por ahora**. Requisitos reales:

- Responder preguntas y ejecutar lo que se le pida.
- Soportar **tool calling**: decide entre *responder* / *buscar en internet* / *ejecutar comando*.
- **Acceso a internet** mediante `ISearchProvider` para dar datos verídicos y actuales
  (la IA decide *cuándo* buscar; el provider ejecuta la búsqueda).

Un modelo pequeño/barato o uno local capaz de function calling es suficiente.
Se avisará cuando una fase exija un modelo avanzado (previsiblemente **Fase 11**:
contexto largo, planificación, resumen de documentos).

### Bucle de razonamiento de la IA (tool calling)
```
Transcript ──> IChatProvider
                  │
                  ├─ responder directo ──────────────> CanonicalResponse
                  ├─ buscar (ISearchProvider) ─┐
                  │                            └─> re-pregunta con resultados ─> CanonicalResponse
                  └─ ejecutar (ICommand) ─────────────> CanonicalResponse
```

## 9. Decisiones abiertas (pendientes)

1. **Proveedor de IA concreto** — interfaz lista; falta elegir (OpenAI / Claude / local).
2. **Proveedor de búsqueda** — DuckDuckGo (gratis, sin API key) como opción por defecto sugerida.
3. **Idioma canónico** — propuesta: canónico = idioma de entrada (español).
4. **Empaquetado** — PyInstaller para el `.exe` final (Fase 12).
```

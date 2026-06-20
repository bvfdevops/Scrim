# SCRIM

Asistente de escritorio para Windows controlado por voz e IA, con **idioma de entrada,
idioma en pantalla e idioma de voz configurables de forma independiente**.

> Estado actual: **diseño de arquitectura**. Esqueleto de módulos y contratos SOLID
> definidos; aún sin lógica implementada.

## Documentación

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — arquitectura, flujo de datos, contratos y fases.

## Estructura

```
scrim/
├── core/        # núcleo: contratos (interfaces), modelos, motor, eventos, estado
├── pipelines/   # separación canal pantalla / canal voz
├── ai/          # proveedores de IA, traducción y memoria (proveedor por decidir)
├── speech/      # STT y wake word
├── voice/       # TTS (Edge, Piper...)
├── commands/    # comandos locales
├── ui/          # interfaz PySide6
├── storage/     # SQLite y configuración
└── plugins/     # extensiones
```

## Principio clave

El núcleo (`scrim/core/`) depende **solo de interfaces**. Las implementaciones
concretas (proveedor de IA, TTS, STT...) se inyectan en `main.py`. Así se añaden
funciones sin tocar el núcleo (Open/Closed).
```

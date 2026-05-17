# OpenClaw Autonomous YouTube Summarizer Skill

Este proyecto proporciona un skill inteligente de transcripción y resumen automático de videos de YouTube diseñado específicamente para el agente de IA **OpenClaw**. Expone una interfaz FastAPI local que permite al LLM extraer la transcripción de cualquier video y sintetizar resúmenes, puntos clave o responder preguntas específicas basadas en el audio del video de manera completamente autónoma.

## Características Destacadas

*   **Identificación Robusta de Videos (`extract_video_id`)**: Utiliza expresiones regulares para extraer de manera impecable el identificador de 11 caracteres de YouTube, soportando enlaces estándar (`youtube.com/watch?v=`), enlaces acortados (`youtu.be/`) o integraciones embebidas (`youtube.com/embed/`).
*   **Transcripción Multilingüe Priorizada (`fetch_raw_transcript`)**: Descarga los subtítulos utilizando fallback de idiomas prioritarios: inglés (`en`), rumano (`ro`) y español (`es`).
*   **Control Tolerante a Fallos**: Captura excepciones críticas de YouTube (`TranscriptsDisabled` y `NoTranscriptFound`) de forma elegante, devolviendo cadenas de texto limpias que explican el problema al LLM en lugar de lanzar volcados de error en la consola.
*   **Guardia de Memoria contra Context Overflow**: Limpia las marcas de tiempo e integra los segmentos en una sola cadena uniforme. Si el texto supera los **20,000 caracteres**, lo trunca al límite y le inyecta una advertencia explícita: `[WARNING: TRANSCRIPT TRUNCATED DUE TO LENGTH LIMITS]` para que el LLM no sature su ventana de atención.
*   **Registro Automatizado de Herramientas**: Al desplegar el servidor FastAPI en el puerto `5004`, el servicio realiza un auto-registro directo en el Gateway de OpenClaw (`http://127.0.0.1:18789/api/tools/register`), configurando descripciones y metadatos de uso ideales para el LLM.

## Estructura del Código

```text
openclaw_youtube_summarizer_skill/
├── README.md
├── requirements.txt
├── youtube_tools.py
└── main.py
```

## Guía de Instalación y Puesta en Marcha

1. Instala las dependencias necesarias:
   ```bash
   pip install -r requirements.txt
   ```
2. Inicia la aplicación FastAPI:
   ```bash
   python main.py
   ```

El servidor local se levantará en `http://127.0.0.1:5004` y realizará el registro del skill de manera transparente e inmediata en OpenClaw.

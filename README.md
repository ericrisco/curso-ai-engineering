# Curso de AI Engineering, gratis y en español

Material del curso de [Eric Risco Lab](https://www.youtube.com/@ericriscolab). Cada clase tiene su vídeo y su carpeta, con un cuaderno que se abre en Google Colab y se ejecuta desde el navegador.

Empieza desde cero. Solo necesitas saber un poco de Python, y en las primeras clases ni eso: se explica línea por línea.

## Clases

| Clase | Qué construyes | Cuaderno | Vídeo |
|---|---|---|---|
| [01 · Agentes de IA desde cero](clases/01-agentes-de-ia-desde-cero/) | Un agente que pide la leche de una cafetería | [Abrir en Colab](https://colab.research.google.com/github/ericrisco/curso-ai-engineering/blob/main/clases/01-agentes-de-ia-desde-cero/cuaderno.ipynb) | Próximamente |

Se añade una carpeta con cada vídeo nuevo.

## Cómo usarlo

**En el navegador.** Entra en la carpeta de la clase y pulsa *Abrir en Colab*. No hay que instalar nada.

**En tu ordenador**, con Python 3.11 o superior:

```bash
git clone https://github.com/ericrisco/curso-ai-engineering.git
cd curso-ai-engineering
python3 -m venv .venv
source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

## Claves de API

- Siempre que se puede, el cuaderno arranca sin clave, en modo `simulado`, con respuestas grabadas de una ejecución real.
- Para usar un modelo de verdad puedes elegir entre Anthropic, OpenAI, OpenRouter, Together y Nextbit. OpenRouter tiene [modelos gratuitos](https://openrouter.ai/models?max_price=0), con un límite de peticiones al día. No les mandes datos privados.
- Guarda las claves en los secretos de Colab o en variables de entorno. Nunca dentro de un cuaderno.

## ¿Has encontrado un error?

Abre un *issue* y di qué clase es, qué celda falla y qué mensaje sale.

## Licencia

[MIT](LICENSE). Puedes usar, modificar y compartir el código, también en proyectos comerciales, si mantienes el aviso de licencia.

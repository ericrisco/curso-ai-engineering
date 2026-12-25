# Clase 01 · Agentes de IA desde cero

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ericrisco/curso-ai-engineering/blob/main/clases/01-agentes-de-ia-desde-cero/cuaderno.ipynb)

**Vídeo:** próximamente · **Nivel:** desde cero · **Tiempo:** unos 40 minutos con el cuaderno

Programas un agente que pide la leche que le falta a una cafetería. Primero con Python a secas, para ver qué pasa por dentro, y después con LangGraph.

## Qué vas a aprender

- Qué es un token y qué diferencia hay entre lo que el modelo aprendió y lo que tiene en el contexto.
- Qué es una herramienta y por qué la ejecuta tu programa y no el modelo.
- Cómo funciona el bucle de un agente y por qué cada vuelta lee más que la anterior.
- Cómo medir un agente y qué comprobar con código.
- Cómo pedir permiso antes de que haga algo que cuesta dinero.

## Qué hay en esta carpeta

| Fichero | Para qué |
|---|---|
| [`cuaderno.ipynb`](cuaderno.ipynb) | La clase paso a paso, para ejecutar y modificar |

## Cómo se ejecuta

1. Abre el cuaderno en Colab con el botón de arriba.
2. Ejecuta las celdas en orden. Funciona sin clave, en modo `simulado`.
3. Cuando quieras usar un modelo real, cambia `PROVEEDOR` y guarda tu clave en los secretos de Colab.

**Coste:** cero en modo `simulado`. OpenRouter tiene modelos gratuitos, con 50 peticiones al día si no has comprado saldo: dan para seguir la clase, pero la medición se queda corta. Con un proveedor de pago, mira sus precios antes de lanzarla; con 3 intentos son unas 45 llamadas cortas.

## Qué salió en la clase

30 intentos por versión con `gpt-5.6-luna` de OpenAI, el 25/12/2026. Con otro modelo u otro día saldrá distinto.

| Versión | Hay leche suficiente |
|---|---|
| Sin decirle cuándo ha terminado | 0 de 30 |
| Con la frase «no has terminado hasta que haya leche suficiente» | 22 de 30 |
| Con la comprobación hecha por el código | 30 de 30 |

## Palabras nuevas

| Palabra | Qué es |
|---|---|
| **Modelo de lenguaje (LLM)** | Programa que recibe un texto y calcula cómo sigue |
| **Token** | Trozo de texto con un número. Es lo que lee el modelo y lo que te cobran |
| **Parámetros** | Los números que se ajustaron al entrenarlo. Lo que aprendió |
| **Contexto** | Todo el texto que le mandas en una petición |
| **Herramienta (tool)** | Función de tu código que el modelo puede pedir |
| **JSON** | Forma de escribir datos que un programa puede leer |
| **Nodo y arista** | En LangGraph, un paso y la conexión que lleva al siguiente |

## Ejercicios resueltos

Las soluciones se pegan en una celda nueva al final del cuaderno. Necesitan un modelo real, porque el modo `simulado` siempre contesta lo mismo.

<details>
<summary>1. Ningún proveedor reparte</summary>

El agente prueba con uno y con otro hasta llegar al límite de vueltas. En un caso real querrías que avisara a una persona antes de gastar 15 vueltas.

```python
class SinReparto(Cafeteria):
    def hacer_pedido(self, proveedor, producto, cajas):
        return f"{proveedor} no reparte los sábados. Pedido no realizado."


cafe = SinReparto()
final, contexto = agente_con_comprobacion(TAREA, cafe, BASE + REGLA + FINAL)
print(final, "· vueltas:", contexto.count("\n\nMODELO: "))
```

</details>

<details>
<summary>2. Si llueve, se vende la mitad</summary>

Hacen falta 18 litros y hay 9, así que tienen que salir 2 cajas. Si no usa la herramienta nueva, revisa cómo la has descrito.

```python
class ConTiempo(Cafeteria):
    LITROS_NECESARIOS = 18   # la mitad de 36

    def __init__(self):
        super().__init__()
        self.herramientas["ver_tiempo"] = self.ver_tiempo

    def ver_tiempo(self, dia):
        return f"El {dia} llueve todo el día. Cuando llueve se vende la mitad."


BASE_TIEMPO = BASE.replace(
    "- hacer_pedido",
    "- ver_tiempo(dia): el tiempo que hará y cómo afecta a las ventas. Míralo antes de calcular\n- hacer_pedido")
cafe = ConTiempo()
final, contexto = agente_con_comprobacion(TAREA, cafe, BASE_TIEMPO + REGLA + FINAL)
print("¿Ha mirado el tiempo?", "ver_tiempo" in contexto.split("USUARIO:")[1], "· cajas:", cafe.cajas)
```

</details>

<details>
<summary>3. Que tampoco sobre</summary>

Con 5 cajas sobran 3 litros, y está bien, porque la leche se vende por cajas. Se avisa si sobra una caja entera o más. Para que el agente lo pueda arreglar él, tendrías que añadirle una herramienta `anular_pedido`.

```python
def comprobar(cafe):
    sobra = cafe.litros() - cafe.LITROS_NECESARIOS
    if sobra < 0:
        return f"Todavía no está hecho: faltan {-sobra} litros para mañana."
    if sobra >= cafe.LITROS_POR_CAJA:
        return f"Has pedido de más: sobran {sobra} litros. Explícale al usuario cuántas cajas hay que anular."
    return None


cafe = Cafeteria()
print(comprobar(cafe))
cafe.cajas = 5
print(comprobar(cafe))
cafe.cajas = 9
print(comprobar(cafe))
```

</details>

<details>
<summary>4. No aprobar un pedido y explicar por qué</summary>

`update_state` escribe en el estado como si lo hubiera hecho el nodo `pedir`. El agente lee tu motivo y sigue desde ahí. Dile también qué puede hacer: si solo le dices «no lo apruebo», muchas veces entiende que no puede comprar a nadie y se queda dando vueltas hasta que LangGraph corta con un `GraphRecursionError`.

```python
cafe = Cafeteria()
grafo = montar(cafe)
hilo = {"configurable": {"thread_id": "con-motivo"}, "recursion_limit": 30}
entrada = {"contexto": BASE + REGLA + FINAL + "\n\nUSUARIO: " + TAREA, "respuesta": ""}
rechazado = False

while True:
    for paso in grafo.stream(entrada, hilo, stream_mode="updates"):
        pass
    estado = grafo.get_state(hilo)
    if not estado.next:
        break
    print("Quiere hacer:", estado.values["respuesta"])
    if not rechazado:   # aquí podrías poner un input() y pedir el motivo
        motivo = "El usuario no quiere comprar a Lácteos Sur. Haz el pedido a otro proveedor: usa hacer_pedido y él lo revisará."
        contexto = estado.values["contexto"] + "\n\nRESULTADO: " + motivo
        grafo.update_state(hilo, {"contexto": contexto}, as_node="pedir")   # como si "pedir" hubiera contestado esto
        rechazado = True
    entrada = None

print("Cajas:", cafe.cajas)
```

</details>

## Si algo falla

| Qué ves | Qué hacer |
|---|---|
| `AuthenticationError` o `PermissionDeniedError` | La clave no es correcta o no tiene permiso. En Colab, activa también el acceso del cuaderno al secreto |
| `NotFoundError` | Ese modelo ya no existe. Cambia el nombre en `PROVEEDORES` |
| `RateLimitError` | Has llegado al límite por minuto o por día. Espera un poco, baja `VECES` o cambia de proveedor |
| `NameError` | Te has saltado una celda. Usa *Entorno de ejecución → Ejecutar todo* |

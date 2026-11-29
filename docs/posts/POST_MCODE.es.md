# Hilo para X — nueve semanas con MiniMax Code, medido

> Uso sugerido: 1 post principal + replies encadenados. Cada bloque `[POST n]` es un
> tweet o un reply. Deja espacio para adjuntar demos y capturas en cada uno.
> Cifras verificadas contra el almacén local de sesiones (55 sesiones de trabajo,
> 7.600 tool calls, 0 timeouts dentro de una sesión de trabajo) — ver
> `REPORTE_ERA_MCODE.md`.
> Publica el enlace al repositorio, no las cifras sueltas, para que el hilo se pueda
> leer.

---

## [POST 1 — gancho]

Nueve semanas de MiniMax Code, medidas contra el propio almacén de sesiones del
agente. No es un benchmark ni un testimonio: 55 sesiones de trabajo, 7.600 tool calls
y 491 archivos, y cada número se regenera con un script.

Esto es lo que pasó de verdad, incluida la parte que dolió. 🧵

*Adjuntar: `vistera/shots/vistera-demo.mp4` — 65s, listo tal cual.*

---

## [POST 2 — qué construyó]

El trabajo no fueron prompts de juguete. Fueron auditorías de repos reales, un juego de
tácticas que corre entero en el navegador, un juego de mesa publicado en itch.io, un
motor de grafos en Rust con visor 3D y un informe de ingeniería inversa del engine de
Left 4 Dead 2.

El inventario completo de las 55 sesiones está en el repo, con el id de cada sesión
para que los conteos se puedan revisar.

*Adjuntar: `demo/graphium-demo.mp4` — 63s.*

---

## [POST 3 — el arnés se sostiene**

El número que no esperaba: **cero timeouts** dentro de una sesión de trabajo en toda la
ventana. La tasa de error de 3,5 % es casi toda cosa de `grep` sin coincidencias y
tests que fallan a propósito.

El agente se recuperó de todos sin que muriera ninguna sesión. Eso es lo que en la
práctica significa que el bucle aguantó.

---

## [POST 4 — qué cambió en mi forma de trabajar]

Las últimas tres semanas los briefs dejaron de hacer preguntas y empezaron a dar
restricciones: trabaja solo en este worktree, solo estos archivos, nadie te puede
responder, elige lo más simple y anótalo.

Ese modo es donde el agente rinde más. El análisis del grafo económico terminó en 32
tool calls y 2 archivos; los textos de valoración TSM, en 78 tool calls y 4 archivos.
Sin interrupciones y con entregable terminado.

*Adjuntar: una captura corta de la corrida del grafo económico L0 o de los textos TSM.*

---

## [POST 5 — la parte honesta: el saldo mató más sesiones que el modelo]

18 de 55 sesiones registraron `insufficient balance (1008)`. En 15 de ellas ese error
fue el estado terminal. El trabajo escrito en disco sobrevivió; la sesión no, y la
siguiente tuvo que arrancar otra vez desde el prompt.

Esa es mi primera petición al equipo: que una recarga de saldo reanude la sesión en
vez de terminarla.

---

## [POST 6 — las otras peticiones]

Tres más chicas, todas medidas:

- Un contador de consumo por sesión. El almacén no guarda costo de tokens ni de
  créditos, así que la única señal de costo que tengo es el error mismo.
- Un editor que re-anclare. 46 fallos del editor fueron problemas de anclaje, y
  recuperarse costaba una lectura extra cada vez.
- Un fallback cuando el host del runtime no puede pedir permiso. 21 tool calls
  murieron con `HOST_CAPABILITY_UNAVAILABLE` y sin reintento.

---

## [POST 7 — cierre]

Nueve semanas, una cuenta, una familia de modelos. No es un benchmark contra nada,
solo un ejemplo trabajado de cómo queda un repo cuando un agente trabaja en él durante
dos meses.

Si trabajas con MiniMax Code y quieres comparar notas sobre qué funcionó, todas las
cifras están en el repo y cada número tiene el comando que lo reproduce.

*Adjuntar: collage de los entregables del periodo — VÍSPERA, CARCOSA, mesa-de-rol,
Graphium, el informe de L4D2.*

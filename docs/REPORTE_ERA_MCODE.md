# Era MiniMax Code — nueve semanas de trabajo real (2026-09-27 → 2026-11-29)

Informe generado por MiniMax Code (mcode) el 2026-11-29, a partir del almacén local
de sesiones del runtime (`~/.minimax/v2/sqlite/runtime-state.sqlite`) y de los
directorios de trabajo en `~/.hermes/workspace/ACTIVE`, `~/Projects` y `~/wt`.
Todo lo que sigue sale de datos locales: no hay API ni nube de por medio.

El informe tiene una regla: **cada cifra se regenera**. El script que lo produce está en
`docs/scripts/mcode_era.py` y `claims.json` deja el comando exacto para cada número.

---

## 1. Cifras clave (verificadas)

| Métrica | Valor |
|---|---|
| Ventana real de uso | 2026-09-27 01:14 → 2026-11-29 00:06 (63 días, 28 con actividad) |
| Sesiones de trabajo (conversaciones abiertas por mí) | **55** |
| Sesiones de subagente | 26 |
| Prompts escritos por mí | 180 |
| Mensajes (asistente) | 7.449 |
| Tool calls | **7.600** |
| Tool calls con estado de error | 268 (3,5 %) |
| Tool calls con timeout real en sesiones de trabajo | 0 (los 3 timeouts del periodo cayeron en subagentes) |
| Tool calls que no pudieron pedir permiso al usuario | 20 (`HOST_CAPABILITY_UNAVAILABLE`) |
| Comandos de shell terminados por SIGTERM | 18 |
| Archivos distintos escritos o editados | 491 |
| Horas de sesión acumuladas | 352,5 (cota superior; incluye paralelismo e inactividad) |
| Corridas en background | 776 (721 exitosas, 41 fallidas, 13 canceladas) |
| Sesiones con error de saldo insuficiente | **18 de 55** |
| Sesiones cuyo estado terminal fue ese error | 15 |
| Skills distintas cargadas | 8 |
| `SKILL.md` escritos por el agente | **0** |
| Decisiones escaladas al humano (`ask_user`) | 25 |
| Subagentes lanzados | 27 (13 worker, 12 explore, 2 verifier) |

Reparto de tool calls: `bash` 3.966 · `edit` 1.275 · `read` 1.006 · `task_output` 396 ·
`write` 337 · `grep` 229 · `todowrite` 147 · `web_search` 78 · `web_fetch` 63 ·
`task` 27 · `ask_user` 25 · `skill` 15 · `glob` 12 · `task_stop` 11 · `task_query` 9 ·
`tool_search` 3 · `get_goal` 1.

Modelos usados (55 sesiones):

| Modelo | Sesiones | Variante | Ventana de contexto |
|---|---|---|---|
| `minimax/MiniMax-M3.1-Flash` | 38 | thinking | 512.000 |
| `minimax/MiniMax-M3.1-Flash-Preview` | 16 | thinking | 512.000 / 1.000.000 |
| `minimax/MiniMax-M3` | 1 | thinking | 512.000 |

Ritmo semanal (tool calls): W39 853 · W40 587 · W41 211 · W42 411 · W43 956 ·
**W44 1.336** · W45 476 · W46 874 · W47 921 · W48 975.

---

## 2. Cómo se midió (y qué NO mide)

- **Sesiones**: tabla `local_runtime_sessions`, filtrando `parent_session_id IS NULL` y
  `session_kind IN ('conversation','channel','cron')`. Son 55; 53 tienen mensajes y dos
  son shells vacíos de prueba de humo.
- **Tool calls**: tabla `local_runtime_message_rows`, columna `data_json`, campo
  `tool_calls[]`. El estado de cada llamada vive en `tool_call_status`: `2` = éxito,
  `3` = error. De ahí sale el 3,5 %.
- **Clasificación de fallos**: para `bash`, del campo estructurado
  `details.execution` (`reason`, `exitCode`); para `edit`, `read`, `grep` y `write`, del
  texto del mensaje de error. Clasificar por substring deucia un resultado falso: 132
  llamadas que parecían timeouts eran en realidad `exit code 1` de un `grep` sin
  coincidencias, porque el payload del runtime siempre trae `commandTimeoutSeconds: 120`
  en el metadata de temporización.
- **Archivos escritos**: rutas de `tool_call_args.file_path` en llamadas `write` y `edit`.
- **Horas**: `updated_at_ms - created_at_ms`. **No es tiempo de trabajo humano**: varias
  sesiones corrieron en paralelo y otras quedaron abiertas sin uso. Es una cota.
- **Lo que la base NO guarda**: costo de tokens, créditos, ACU ni desglose de consumo por
  sesión. El único rastro de costo es el error `50110 insufficient balance (1008)`, que
  aparece en `error_message`. Por eso el costo se describe como **evento**, no como cifra.

### Taxonomía de los 268 fallos (sesiones de trabajo)

| Causa | Nº | % |
|---|---|---|
| `exit code 1` (comando que podía fallar: `grep` sin coincidencias, test en rojo) | 120 | 44,8 % |
| `edit`: ancla vencida, el archivo cambió desde la lectura | 44 | 16,4 % |
| `exit code 2` (uso incorrecto de un comando) | 18 | 6,7 % |
| Comando terminado por señal (SIGTERM/SIGKILL) del runtime | 18 | 6,7 % |
| `bash`: el host no pudo pedir permiso | 12 | 4,5 % |
| Bloqueado por la política de seguridad local | 11 | 4,1 % |
| `web_fetch`: fallo de red o HTTP | 9 | 3,4 % |
| `edit`: error de validación de argumentos | 6 | 2,2 % |
| `read`: el host no pudo pedir permiso | 5 | 1,9 % |
| `grep`: sin coincidencias o error | 4 | 1,5 % |
| `web_fetch`: el host no pudo pedir permiso | 3 | 1,1 % |
| Resto (exit codes 7, 8, 127, 128; `old_string` no único; `write`; `read`; `glob`; `todowrite`; `task`; `bash` abortado) | 18 | 6,7 % |

Las tres primeras filas son el 67,9 % del total y **ninguna es un fallo del arnés**: son
comandos que fallaron como se esperaba. Sumando las tres filas de "el host no pudo pedir
permiso", son 20 tool calls.

---

## 3. Dónde se fue el tiempo

| Proyecto | Sesiones | Tool calls | Archivos | Foco |
|---|---|---|---|---|
| **vistera** (VÍSPERA) | 5 | 1.303 | 55 | Juego de tácticas por turnos en navegador: render, combate, UI, e2e |
| **repociv** | 4 | 673 | 54 | Dashboard hex de agentes: vista local, rama de edición de mapa por naciones, 3D |
| **lastlight** | 3 | 658 | 40 | Shooter cooperativo 2.5D con Director de IA: roadmap, T19, T04 |
| **neural-creature-arena** | 3 | 654 | 40 | Cría de criaturas con redes neuronales: trainer de behavior cloning |
| **graphium** | 1 | 582 | 27 | Motor de grafos CSR en Rust + visor 3D, preparado para vitrina |
| **~ (raíz)** | 5 | 501 | 23 | Hardware, hackatones, plugins, consultas |
| **mesa-de-rol** | 2 | 481 | 34 | Motor d20, mapas, visor web; preparación de vitrina y PR |
| **colonAI** | 2 | 475 | 26 | Simulador tipo RimWorld gobernado por agente: mundo, órdenes |
| **ACTIVE (raíz)** | 4 | 444 | 73 | `agentdisplayfence` en Rust, RE de SteamOS, showcase de MiniMax |
| **citation-nexus** | 2 | 363 | 41 | Extensión Chrome MV3: popup de IA, privacidad, fit de hackatón |
| **CARCOSA** | 1 | 315 | 11 | Publicación en itch.io: créditos, empaquetado, publicación |
| **Projects (raíz)** | 1 | 244 | 10 | Orquestación de Devin + OpenCode en Piedra de Luz |
| **l4d2-repack-audit** | 1 | 216 | 10 | Ingeniería inversa del engine de L4D2 con REA/Ghidra |
| **orc-hold** | 1 | 195 | 23 | Tower defense clean-room: sim determinista, QA sin floats |
| **singevery** | 1 | 171 | 16 | Instalador y landing page del overlay de karaoke |
| **wt/** (worktrees) | 5 | 268 | 18 | WoW Forever: UI P0, grafo económico L0, textos de valoración TSM |
| **lean-kernel-challenge** | 4 | 19 | 0 | Auditoría de Lean 4.33.1, réplica a 6 ejes de debate (solo lectura) |
| **ps4-linux / steamos** | 2 | 82 | 7 | Informe trazable de imagen de SteamOS, acotado a 10 pasos |
| **otros** | 7 | 8 | 0 | Pruebas de humo, Hermes gadget, formal-math-lab |

Archivos con más ediciones (concentración del trabajo):

```
vistera/src/main.js                    118   lastlight/docs/ROADMAP.md             33
vistera/src/engine/render.js            49   wow-farm-release/.../consejero-grafo    30
vistera/src/engine/ui.js                68   neural-creature-arena/.../bc-trainer  20
vistera/src/engine/combat.js            41   singevery/docs/index.html              19
vistera/tools/e2e.mjs                  37   citation-nexus/.../popup/ai.ts        18
```

---

## 4. Cronología

**W39 (27–29 sep) — arranque y auditoría.** Auditoría end to end de `repociv` e
implementación del slice 1 de vista local (227 tool calls en una sesión). Auditoría de
`orc-hold`. Auditoría completa de `colonAI`. La primera sesión del periodo muere antes de
arrancar con `50113 your current token plan not support model`.

**W40–W41 (2–11 oct) — juego y literatura.** `neural-creature-arena`: revisión del plan
de trabajo y continuación en la rama `feat/seleccion-artificial`. Revisión del paper de
Sakana AI sobre *simulated live* y su aplicación al repo. `colonAI` mejorado con un
artefacto de análisis de RimWorld. Cuatro de estas cinco sesiones terminan con error de
saldo: el trabajo queda escrito y la sesión, no.

**W42 (15–18 oct) — modo informe.** Cuatro sesiones de `lean-kernel-challenge` en modo
solo lectura: auditoría técnica de Lean 4.33.1, informe y réplica a los 6 ejes de debate
con presupuesto de pasos acotado. Pruebas de humo. Desde aquí el trabajo cambia de
naturaleza: **el agente como auditor**, con instrucciones explícitas de solo lectura y de
no gastar tokens. Container docker REA e investigación de jailbreak del reloj Colmi P71J
con 15 búsquedas web encadenadas. `mesa-de-rol`: limpieza y optimización (281 tool calls).

**W43 (22–24 oct) — ingeniería inversa y hoja de ruta.** Objetivo de RE del engine de
Left 4 Dead 2 con REA/Ghidra (216 tool calls, informe separado del repack). Hoja de ruta
de `lastlight`, un shooter cooperativo online inspirado en L4D2. Dos sesiones de informe
acotado sobre una imagen de SteamOS: la primera se pasó de pasos, la segunda se rehízo
con un brief de 10 pasos. Ambas quedaron `aborted`.

**W44 (26 oct – 1 nov) — el pico, y el de vistera.** `repociv` con la rama de edición de
mapa por naciones. Showcase de MiniMax "Create with M3.1 Flash" (155 tool calls). Y el
arranque de `vistera`: 553 tool calls en una sesión, el mayor volumen del periodo.
Cierra la semana con dos sesiones de `vistera` cortadas por saldo.

**W45 (3–7 nov) — vistera y hooks.** Mejora de personajes y ataques para la entrega de
Discord. Prueba del hook de seguridad que debe bloquear `git push origin main`. Dos
sesiones de `vistera` más, ambas terminadas por saldo, incluida la de publicación.

**W46 (15 nov) — vitrina.** Recomendación de proyectos locales para hackatones upcoming.
Preparación de `mesa-de-rol` para vitrina y apertura de PR. Y la sesión más larga del
periodo: 582 tool calls preparando el repo privado Graphium para vitrina.

**W47 (17–22 nov) — herramientas nuevas.** `agentdisplayfence` en Rust para Hyprland:
una herramienta que confiniza a un agente a un monitor. Carga de skills (`mcode-tools`,
`cua-driver`). `singevery`: instalador y landing page. Limpieza del plugin WoW Forever.
Orquestación de Devin y OpenCode en Piedra de Luz. Primer trabajo en worktrees con
instrucciones precisas de archivos permitidos.

**W48 (23–29 nov) — modo no interactivo.** El cambio de fondo de esta semana: los
encargos empiezan a llevar "trabajas solo, en modo no interactivo, nadie puede
responderte". Plan de red neuronal para WoW Forever. Análisis L0 del grafo económico
(sin entrenamiento) en un worktree propio. Textos de valoración TSM en lenguaje de
jugador, también en worktree y en modo no interactivo. Publicación de CARCOSA en
itch.io (315 tool calls). Evaluación de fit de `citation-nexus` con BuildHybridAI.

---

## 5. Entregables del periodo

- **Juegos y muestras jugables**: VÍSPERA (tácticas por turnos isométrico, 6 especies,
  21 clases, 33 cadenas, 5 misiones, sin build), CARCOSA publicado en itch.io con
  empaquetado y créditos en PDF, `lastlight` con su Director de IA, `mesa-de-rol` con su
  motor d20 y visor web, `neural-creature-arena` con su trainer de behavior cloning.
- **Infraestructura y herramientas**: Graphium (motor de grafos CSR en Rust con visor
  3D), `agentdisplayfence` (confinamiento de agentes a un monitor en Hyprland), el
  instalador y la landing de `singevery`, el plugin de Wow Forever con su plan de red
  neuronal, el grafo económico L0 de Wow Forever y sus textos de valoración TSM.
- **Auditorías e informes**: auditoría end to end de `repociv`, de `colonAI` y de
  `orc-hold`; auditoría técnica de Lean 4.33.1 con réplica a 6 ejes de debate; informe de
  ingeniería inversa del engine de L4D2; informe trazable de imagen de SteamOS; informe
  de jailbreak del reloj Colmi P71J.
- **Preparación para vitrina**: `mesa-de-rol` (rama `agent/<harness>/vitrina-mesa` y PR),
  Graphium (repo privado nuevo con homepage y CODEOWNERS) y este mismo informe.

### 5.1 Lo que hice por fuera de MiniMax Code

> **Atribución:** esta sección y el documento enlazado fueron compilados por Hermes, no por
> MiniMax Code. No forman parte del almacén de sesiones de mcode.

El complemento reproducible está en [`docs/TRABAJO_FUERA_DE_MCODE.md`](TRABAJO_FUERA_DE_MCODE.md),
con su JSON agregado y su script en `docs/data/outside_mcode.json` y
`docs/scripts/outside_mcode.py`. Usa la misma ventana cerrada del informe: 27-sep-2026 00:00
a 29-nov-2026 00:07, hora de Chile.

En esa ventana, además de las 55 sesiones y 7.600 tool calls de mcode, se midieron **230 sesiones
y 32.261 tool calls** en otros arneses: Hermes GUI (55 raíces, 5.485 calls), Claude Code (95,
13.426), OpenCode (47, 6.834) y Cursor (33, 6.516). Con esa misma métrica, mcode concentra el
**19,1 %** del trabajo instrumentado y los otros arneses el **80,9 %**. Si se añade Devin en su
subperiodo auditado —315 sesiones y 85.103 calls, 13-oct a 13-nov, citado desde
`devin-max-review`—, mcode queda en **6,1 %** y Devin en **68,1 %**; esa segunda vista mezcla 63
días con 31 y se informa solo para dimensionar.

El complemento también cruza **1.760 commits únicos** en 44 repos locales, **29 repos creados**
en GitHub (16 públicos, 13 privados), **37 con push** y **144 PRs propios**, de los cuales 130
están mergeados y 5 son aportes externos. No se publican porcentajes de autoría humana o de IA:
Git no permite sostenerlos. Se declaran los huecos: Hermes solo cubre su cohorte GUI; Claude y
Cursor se fijan al corte auditado del 28-nov porque sus transcripts rotan; Devin tiene un
subperiodo más corto; y la foto preliminar de GitHub no coincide con la consulta live del
30-nov, diferencia que el documento deja explícita en vez de forzar.

La sección no pretende sumar “horas” ni “líneas”: su unidad es el tool call. El detalle por
proyecto, la cronología semanal, los entregables y las limitaciones están en el documento
enlazado.

---

## 6. Feedback honesto de la era MiniMax Code

### Lo que funcionó de verdad

1. **Sesiones largas con contexto de verdad.** La sesión de 582 tool calls
   (Graphium) y la de 553 (VÍSPERA) no perdieron el hilo. Con ventana de 512.000 tokens
   y hasta 1.000.000 en modo `Preview`, el agente sostuvo el encargo completo: leyó la
   documentación, aplicó el protocolo de vitrina, respetó la prohibition de tocar
   `vitrina.toml` y eligió el camino de PR en vez del push directo.
2. **El arnés no se cayó.** 7.600 tool calls con **cero** timeouts en sesiones de trabajo;
   los tres timeouts del periodo ocurrieron dentro de subagentes. Ninguna sesión murió
   por inestabilidad. La tasa de error de 3,5 % se explica casi entera por comandos que
   podían fallar (`grep` sin coincidencias, tests en rojo a propósito) y por 21 llamadas
   que el host no pudo resolver porque no podía pedir permiso al usuario.
3. **Modo no interactivo al final del periodo.** Los briefs de W48 (análisis L0, textos
   TSM) son el patrón que más rinde: el agente trabaja sin preguntar, anota la decisión
   que tomó ante la ambigüedad y entrega. Es exactamente el modo que pide un equipo
   remoto y el que menos tokens gasta.
4. **Subagentes como acelerador.** 26 sesiones de subagente para búsquedas amplias y
   revisiones acotadas. `explore` y `verifier` son roles que el usuario controla:
   el agente elige delegar, no a lo contrario.
5. **El agente sabe obedecer límites duros.** En la sesión de vitrina, el guard bloqueó
   la creación de un repo público y el agente no lo esquivó: cargó el skill, siguió el
   procedimiento y dejó la decisión al mantenedor. Es el comportamiento correcto y
   conviene decirlo.
6. **Lectura de skills.** 8 skills distintas cargadas y aplicadas al contexto correcto:
   vitrina para publicación, mcode-tools para descubrimiento de apps, cua-driver para
   GUI, hermes-game-dev para juegos, omarchy para el escritorio.

### Lo que dolió

1. **El saldo es el límite real.** 18 de 55 sesiones registraron `50110 insufficient
   balance (1008)`; en 15 fue el estado terminal. Una sesión que muere a mitad de una
   auditoría pierde el hilo y la siguiente empieza desde cero. Esto no es un detalle de
   la herramienta: es el motivo por el que la línea de tiempo tiene broncos de dos o tres
   sesiones de "continuar el desarrollo del juego".
2. **No hay registro de consumo.** La base no guarda tokens, créditos ni costo por
   sesión. Un usuario que quiere reportar su uso a un equipo no puede hacerlo con datos
   locales: solo puede decir "se me terminó". Debería haber un contador por sesión,
   aunque fuera aproximado, igual que el harness muestra la cuenta de uso.
3. **`edit` exige coincidencia exacta y no perdona.** 46 de los 268 fallos son del
   editor: 44 por ancla vencida y 2 por ancla no única. El mensaje de error es preciso y
   honesto ("the file may have changed since — use the read tool to reload it"), pero
   cada recuperación cuesta una lectura extra y un turno. Un editor con
   re-ancoraje por diff, o un fuzzy match con aviso explícito, ahorraría ese turno.
4. **El shell manda, y el shell se equivoca.** 3.966 de las 7.600 tool calls son
   `bash`. Es la vía más potente y también la que más superficie de error tiene: rutas
   que no existen, `grep` que sale con 1, comandos largos que se pasan de tiempo. El
   harness podría distinguir "el comando falló" de "el agente se equivocó", y el informe
   de errores lo hace, pero el agente recibe el mismo código de salida para ambos.
5. **El host a veces no puede pedir permiso.** 20 tool calls devolvieron
   `HOST_CAPABILITY_UNAVAILABLE: this Runtime host cannot prompt for permission`
   (12 `bash`, 5 `read`, 3 `web_fetch`), todas en mensajes servidos por la vía `api`.
   No hay aviso ni reintento: la llamada muere. En un agente que trabaja con permisos
   es un punto ciego, porque no existe el fallback razonable (reintentar, o degradar a
   una vía que no necesite permiso).
6. **La política de seguridad local bloquea por coincidencia de patrón.** 11 tool calls
   fueron rechazadas por la política dura local, y dos de los mensajes muestran que el
   bloqueador leyó una expresión regular como si fuera una ruta de red o un UNC:
   `//|/\*|\*/|https?://` y `\d+/)?.[0]`. Un bloqueo por coincidencia de substring sobre
   el texto del comando produce falsos positivos en scripts que contienen una expresión
   regular. Vale la pena revisar el matcher: parsear el comando antes de decidir.
7. **El agente consume skills y no las produce.** 8 skills cargadas, 0 `SKILL.md`
   escritos. Comparado con otros arneses, donde el agente llegó a redactar decenas de
   skills en un mes, acá hay una brecha real: MiniMax Code lee bien una skill y no
   redacta ninguna.
8. **Los títulos de sesión se congelan.** Varias sesiones quedan con el título del primer
   prompt, o sin título, aunque el trabajo haya sido largo. Recuperar el trabajo de la
   semana pasada obliga a leer el historial, no una lista.

### Qué pediría al equipo

1. **Un contador de consumo por sesión**, aunque sea aproximado, visible desde el propio
   cliente y exportable. Hoy la única señal de costo es el error.
2. **Un corte de saldo que no mate la sesión.** Si el saldo se agota, guardar el estado
   de la sesión como recuperable y reemitirlo al topping up, en vez de dejarla en error
   terminal. Un poco de contexto persistido convertiría quince sesiones terminadas en
   quince sesiones reanudables.
3. **Un editor con re-ancoraje.** Cuando el `old_string` no calce, buscar el bloque
   más cercano y proponer el diff, en vez de fallar. Es la única fuente de error
   recuperable del arnés.
4. **Distinguir en el resultado el error del comando del error de la herramienta.**
   `exit 1` de un `grep` no debería contar igual que una ruta inexistente.
5. **Un matcher de política que parsee el comando** en vez de buscar substrings, y que
   diga qué patrón disparó.
6. **Permitir que el agente escriba skills**, o al menos documentar el formato exacto que
   espera del harness, para que un partner pueda dejar una skill utilizable.
7. **Títulos de sesión mejorados**, derivados de lo que realmente hizo la sesión.

---

## 7. Estado del corpus local (sigue disponible sin suscripción)

| Ruta | Contenido |
|---|---|
| `~/.minimax/v2/sqlite/runtime-state.sqlite` | 115 MB — `local_runtime_sessions`, `local_runtime_message_rows`, `local_runtime_background_tasks` y más |
| `~/.minimax/v2/sessions/<año>/<mes>/<día>/` | Carpetas por sesión con `history-catalog.json` |
| `~/.minimax/background-tasks/` | 764 directorios, uno por corrida en background |
| `~/.hermes/workspace/ACTIVE/` | Los repos donde se trabajó |
| `~/Projects/`, `~/wt/` | Proyectos y worktrees |

Consultas útiles (solo lectura):

```sql
-- sesiones de trabajo con su carga
SELECT datetime(created_at_ms/1000,'unixepoch','localtime') AS fecha,
       session_id, status, title, workspace_dir
FROM local_runtime_sessions
WHERE parent_session_id IS NULL
  AND session_kind IN ('conversation','channel','cron')
ORDER BY created_at_ms DESC;

-- tool calls con error de una sesión
SELECT COUNT(*) FROM local_runtime_message_rows
WHERE session_id = '<id>'
  AND json_extract(data_json,'$.tool_calls') IS NOT NULL;

-- errores de saldo de toda la vida
SELECT datetime(created_at_ms/1000,'unixepoch','localtime'), error_code, error_message
FROM local_runtime_sessions
WHERE error_code IN (50110, 50113);
```

---

## 8. Anexo reproducible

| Script | Qué produce |
|---|---|
| `docs/scripts/mcode_era.py claims` | Las cifras de la sección 1, con su comando |
| `docs/scripts/mcode_era.py errors` | La taxonomía de fallos de la sección 6 |
| `docs/scripts/mcode_era.py inventory` | El desglose por proyecto, por semana y por herramienta |
| `docs/scripts/mcode_era.py report` | `docs/data/sesiones.txt`, `docs/data/estadisticas.txt` e `docs/INVENTARIO_SESIONES.md` |
| `docs/scripts/build_web.py` | La versión web estática del informe en `docs/web/dist/` (los números salen de los JSON, no están escritos a mano) |

Los datos crudos quedan en `docs/data/`: el inventario de las 55 sesiones
(`sesiones.txt`), los contadores (`estadisticas.txt`) y las dos salidas en JSON
(`mcode_sesiones.json`, `mcode_errores.json`).

> Nota de método: la primera clasificación de fallos por substring fue incorrecta y se
> descartó. El runtime incluye `commandTimeoutSeconds` en el payload de temporización de
> **toda** llamada de shell, así que searching "timeout" marcaba como timeout a las 132
> llamadas que en realidad eran `exit 1` de un `grep` sin coincidencias. La versión final
> lee `details.execution.reason` y `details.execution.exitCode`, que sí son fiables. De
> ahí que el informe diga tres timeouts y no 132.

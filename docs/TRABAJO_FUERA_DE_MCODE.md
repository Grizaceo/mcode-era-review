# Trabajo fuera de MiniMax Code

**Complemento del `REPORTE_ERA_MCODE.md`.** Mide el trabajo hecho con otros arneses en la
misma ventana temporal y lo contrasta con las cifras auditadas de MiniMax Code.

- **Ventana cerrada:** `[2026-09-27T00:00:00-03:00, 2026-11-29T00:07:00-03:00)`.
- **Equivalente UTC:** `[2026-09-27T03:00:00Z, 2026-11-29T03:07:00Z)`.
- **Generado:** 2026-11-30, desde `docs/data/outside_mcode.json`.
- **Script:** `docs/scripts/outside_mcode.py`.
- **Página independiente:** `docs/web/dist/fuera-de-mcode.html`.

Las cifras de mcode no se recalculan aquí: se leen de `docs/data/mcode_sesiones.json` y se
mantienen las del informe principal: **55 sesiones, 7.600 tool calls, 491 archivos y 268
herramientas fallidas**. Devin se cita desde `devin-max-review`; no se vuelve a abrir su base
de sesiones.

---

## 1. Alcance, ventana y regla de comparación

Este documento responde una pregunta concreta: **cuánto del trabajo instrumentado del periodo
pasó por MiniMax Code y cuánto por otros arneses**. La unidad principal es el *tool call*, no la
hora, la línea de código ni el valor entregado. Un tool call es una invocación de herramienta
registrada por cada arnés; no es una unidad homogénea de esfuerzo.

La comparación se hace en dos vistas, porque Devin solo tiene un subperiodo auditado:

1. **Ventana completa, sin Devin:** mcode, Hermes GUI, Claude Code, OpenCode y Cursor cubren el
   mismo corte de 63 días. Es la comparación principal.
2. **Con Devin:** se añaden sus 315 sesiones y 85.103 tool calls, pero solo del subperiodo
   `2026-10-13 → 2026-11-13`. Sirve para dimensionar, no para repartir el periodo completo.

No se suman los *archivos distintos* de distintos arneses: el mismo archivo puede aparecer en
varios. Tampoco se suman escrituras y archivos como si fueran la misma métrica. Cada columna se
lee con su definición.

---

## 2. Cifras clave

| Componente | Sesiones | Tool calls | Escrituras o archivos | Fuente |
|---|---:|---:|---:|---|
| MiniMax Code (mcode) | 55 | 7.600 | 491 archivos distintos | `mcode_sesiones.json` |
| Devin, subperiodo 13-oct → 13-nov | 315 | 85.103 | 3.372 archivos | `devin-max-review` |
| Hermes GUI | 55 raíces / 161 filas | 5.485 | 817 `write_file`/`patch`, 178 rutas | `state.db` en solo lectura |
| Claude Code | 95 | 13.426 | 1.330 `Write`/`Edit` | corte auditado 2026-11-28 |
| OpenCode | 47 | 6.834 | 1.123 escrituras, 337 rutas | `opencode.db` en solo lectura |
| Cursor | 33 | 6.516 | 1.114 escrituras, 282 rutas | corte auditado 2026-11-28 |
| Git local, 70 repos | — | — | 1.760 commits únicos, 75 con `Assisted-by` | `git log --all --no-merges` |
| GitHub | — | 144 PRs propios | 29 repos creados; 37 con push; 48 tocados | consulta live `gh` |

**Total de la ventana completa, sin Devin:** 285 sesiones y **39.861 tool calls**. mcode aporta
**7.600 (19,1 %)**; los otros arneses medidos aportan **32.261 (80,9 %)**.

**Con Devin incluido:** 600 sesiones y **124.964 tool calls**. mcode queda en **6,1 %**, Devin en
**68,1 %** y el resto en **25,8 %**. Esta segunda vista mezcla 63 días con un subperiodo de 31
días; se publica para no esconder la escala de Devin, no como reparto temporal.

MiniMax Code también registra **18 sesiones con error de saldo** y **268 herramientas fallidas**.
El detalle semanal de mcode está en `mcode_sesiones.json`; no se altera en este complemento.

---

## 3. Reparto por harness

### 3.1 Tool calls en la ventana completa

| Arnés | Tool calls | % del total medido |
|---|---:|---:|
| Claude Code | 13.426 | 33,7 % |
| MiniMax Code | 7.600 | 19,1 % |
| OpenCode | 6.834 | 17,1 % |
| Cursor | 6.516 | 16,3 % |
| Hermes GUI | 5.485 | 13,8 % |
| **Total** | **39.861** | **100 %** |

El orden por volumen no coincide con el orden por sesiones: Claude Code tiene 95 sesiones y el
mayor número de llamadas; mcode tiene 55 sesiones y el segundo volumen; Hermes tiene las mismas
55 raíces que mcode pero menos llamadas por sesión. El tamaño de sesión importa:

- mcode: **138,2 tool calls por sesión** (7.600 / 55).
- Hermes GUI: **99,7 por raíz** (5.485 / 55).
- Claude Code: **141,3 por sesión** (13.426 / 95).
- OpenCode: **145,4 por sesión** (6.834 / 47).
- Cursor: **197,5 por sesión** (6.516 / 33).

### 3.2 Escrituras observadas

| Arnés | Medida | Valor |
|---|---|---:|
| mcode | archivos distintos escritos | 491 |
| Devin | archivos tocados, subperiodo | 3.372 |
| Hermes GUI | llamadas `write_file` + `patch` | 817 |
| Claude Code | bloques `Write` + `Edit` | 1.330 |
| OpenCode | escrituras con ruta | 1.123 |
| Cursor | escrituras con ruta | 1.114 |

Las definiciones no son equivalentes: mcode y Devin cuentan archivos; Hermes, Claude, OpenCode y
Cursor cuentan llamadas de escritura. Por eso no se ofrece un total único de “archivos escritos”
ni un porcentaje de código atribuible.

### 3.3 Fuentes y controles

- **mcode:** suma exacta de `sessions[].tool_calls`; `distinct_files_written` y `failed` salen del
  JSON auditado. `validation.ok` exige 55 sesiones, 7.600 calls, 491 archivos, 268 fallos y 18
  sesiones de cuota.
- **Devin:** `315` sesiones reales y `85.103` calls desde `data/estadisticas.txt` y
  `REPORTE_ERA_DEVIN.md`. Semanas: W42 60, W43 35, W44 90, W45 63, W46 67 sesiones.
- **Hermes GUI:** cohorte `source='gui'`, raíces con `parent_session_id IS NULL` iniciadas en la
  ventana, más sus continuaciones. Son 161 filas y 55 raíces; **no es todo Hermes**. CLI, desktop,
  Telegram, cron y subagentes quedan fuera de esta cifra.
- **Claude Code:** 95 sesiones, 13.426 calls y 1.330 escrituras del corte auditado del 2026-11-28.
  El parser vivo solo comprueba W45–W48 porque los transcripts de W44 ya fueron rotados.
- **OpenCode:** 47 sesiones raíz de `session_v2` y calls deduplicados entre `session_message` y
  `session_part`; `execute` cuenta como escritura solo si trae `path`.
- **Cursor:** 33 sesiones y 6.516 calls del corte auditado; se excluyen `subagents` y se valida
  1.114 escrituras.
- **Git local:** 70 repositorios directos en `ACTIVE`, `Projects` y `wt`; 44 con commits en la
  ventana; 1.760 hashes únicos sin merges y 75 con trailer `Assisted-by`.
- **GitHub:** consulta live a la cuenta `Grizaceo`; 29 repos creados (16 públicos, 13 privados),
  37 con push verificado (15 públicos, 22 privados) y 48 con creación o push. Los PRs propios son
  144: 130 mergeados, 12 abiertos y 2 cerrados; 5 son externos.

---

## 4. Dónde se concentró el trabajo

### 4.1 MiniMax Code por proyecto

Los 28 directorios de proyecto de mcode no se reparten por igual. Estos son los 15 primeros por
tool calls; juntos suman **7.275** de los 7.600 (95,7 %).

| Proyecto | Sesiones | Tool calls | Archivos |
|---|---:|---:|---:|
| vistera | 5 | 1.303 | 55 |
| repociv | 4 | 673 | 54 |
| Projects/lastlight | 3 | 658 | 40 |
| neural-creature-arena | 3 | 654 | 40 |
| graphium | 1 | 582 | 27 |
| (home, sin proyecto) | 5 | 501 | 23 |
| mesa-de-rol | 2 | 481 | 34 |
| colonAI | 2 | 475 | 26 |
| ACTIVE | 4 | 444 | 73 |
| citation-nexus | 2 | 363 | 41 |
| CARCOSA | 1 | 315 | 11 |
| Projects | 1 | 244 | 10 |
| l4d2-repack-audit | 1 | 216 | 10 |
| orc-hold | 1 | 195 | 23 |
| singevery | 1 | 171 | 16 |

Los 13 directorios restantes concentran 325 calls. La etiqueta “(home, sin proyecto)” agrupa
sesiones lanzadas desde el directorio personal, no un proyecto identificable.

### 4.2 Devin por proyecto

Devin no publica tool calls por proyecto en el informe auditado; la tabla es de **sesiones**, no
de llamadas. Los grupos principales son: 75 sesiones ad-hoc o desde `home`, 59 de Diké/LexO, 29 de
RepoCiv, 17 de teeworlds-rs, 15 de colonAI, 12 de orc-hold, 12 de vibe-arena, 11 de
neural-brood-rts, 11 de BabelSurvival y 11 de fft-advance-re. Fuente: `REPORTE_ERA_DEVIN.md`.

### 4.3 Git local por repositorio

| Repositorio | Commits en la ventana | Identidades de autor |
|---|---:|---:|
| repociv | 289 | 5 |
| colonAI | 277 | 2 |
| teeworlds-rs | 187 | 2 |
| wow-forever | 179 | 2 |
| neural-brood-rts | 132 | 1 |
| adw-canvas | 72 | 1 |
| alexa-agent-voice-bridge | 71 | 1 |
| reencuentro | 47 | 3 |
| reencuentro-matching | 47 | 3 |
| SqueakKitchen-auditoria | 47 | 3 |
| SqueakKitchen | 47 | 3 |
| orc-hold | 46 | 1 |
| lastlight | 46 | 1 |
| BabelSurvival | 44 | 2 |
| mesa-de-rol | 34 | 1 |

Estos conteos son por directorio y pueden solaparse entre clones del mismo repositorio; el total
global se deduplica por hash: **1.760 commits únicos**. Además, `--all` incluye ramas y forks:
no todos esos commits son autoría de Cristóbal. La tabla mide actividad en el terreno local, no
atribución personal.

### 4.4 Lectura del conjunto

- **RepoCiv, colonAI, teeworlds-rs y Wow Forever** aparecen a la vez en Git y en el trabajo de
  Devin; son los proyectos con más continuidad entre arneses.
- **mcode** se concentró en vistera, RepoCiv, lastlight, neural-creature-arena y Graphium: cinco
  frentes con 3.870 calls, más de la mitad de su volumen.
- **Claude Code y Cursor** aportan el mayor volumen de calls, pero sus transcripts no permiten
  atribuir tool calls por proyecto con la misma precisión que mcode. Esa es una limitación de
  fuente, no un cero.
- **GitHub** no es una medida de esfuerzo: 29 repos creados no implican 29 productos terminados.
  Es una medida de superficie publicada y de actividad de ramas.

---

## 5. Cronología semanal

La tabla usa los tool calls medidos de los cinco arneses de la ventana completa. Devin aparece
solo con sesiones, porque su desglose semanal auditado no trae calls.

| Semana | mcode ses | mcode calls | Devin ses | Hermes ses | Hermes calls | Claude ses | Claude calls | OpenCode ses | OpenCode calls | Cursor ses | Cursor calls | Total calls | mcode % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-W39 | 5 | 853 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 100,0 % |
| 2026-W40 | 2 | 587 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 587 | 100,0 % |
| 2026-W41 | 2 | 211 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 211 | 100,0 % |
| 2026-W42 | 8 | 411 | 60 | 0 | 0 | 0 | 0 | 14 | 2.124 | 0 | 0 | 2.535 | 16,2 % |
| 2026-W43 | 6 | 956 | 35 | 15 | 798 | 0 | 0 | 10 | 2.363 | 15 | 3.841 | 7.958 | 12,0 % |
| 2026-W44 | 10 | 1.336 | 90 | 6 | 358 | 21 | 1.594 | 5 | 158 | 17 | 2.675 | 6.121 | 21,8 % |
| 2026-W45 | 4 | 476 | 63 | 1 | 0 | 19 | 2.610 | 3 | 124 | 1 | 0 | 3.210 | 14,8 % |
| 2026-W46 | 3 | 874 | 67 | 4 | 201 | 25 | 4.317 | 1 | 310 | 0 | 0 | 5.702 | 15,3 % |
| 2026-W47 | 7 | 921 | 0 | 26 | 4.014 | 11 | 2.085 | 8 | 1.306 | 0 | 0 | 8.326 | 11,1 % |
| 2026-W48 | 8 | 975 | 0 | 3 | 114 | 19 | 2.820 | 6 | 449 | 0 | 0 | 4.358 | 22,4 % |

Lectura:

1. **W39–W41 son mcode casi puro.** No es que no existiera otro trabajo: es que las fuentes de
   los otros arneses no registran actividad dentro de la ventana. La conclusión válida es
   “mcode es el único arnés instrumentado”, no “no hubo nada más”.
2. **W43–W44 son el pico de Cursor.** Cursor aporta 6.516 calls en dos semanas; en W43 supera a
   todos los demás juntos.
3. **W46–W48 son el pico de Claude Code.** Pasa de 1.594 calls en W44 a 4.317 en W46 y cierra con
   2.820. En W47 Hermes también sube a 4.014 por la migración y las auditorías de esa semana.
4. **mcode nunca desaparece.** Su suelo semanal es 211 calls (W41) y su techo 1.336 (W44); en la
   segunda mitad del periodo comparte el terreno con todos los demás.
5. **Devin solo cubre W42–W46.** Las semanas W39–W41 y W47–W48 no tienen sesiones Devin
   auditadas; no se rellenan con cero interpretativo.

La caída de mcode en W45 (476 calls) coincide con el arranque fuerte de Claude Code (2.610) y
Cursor (2.675 en W44). No se afirma causalidad: la tabla muestra coexistencia, no reemplazo
demostrado.

---

## 6. Entregables, repos y aportes externos

### 6.1 Superficie GitHub

En la ventana se crearon **29 repositorios** (16 públicos, 13 privados). **37** recibieron push
verificado por la API de actividad (15 públicos, 22 privados) y **48** tuvieron creación o push.
El total de repositorios de la cuenta es 86; la diferencia incluye repos anteriores sin actividad
en el corte y forks sin cambios propios.

Los **144 PRs propios** se reparten en 130 mergeados, 12 abiertos y 2 cerrados. Los 5 aportes
externos son:

- `NousResearch/hermes-agent#142911`
- `NousResearch/hermes-agent#150360`
- `NousResearch/hermes-agent#152965`
- `NousResearch/hermes-agent#159797`
- `alexa/ask-cli#513`

No se cuentan issues, revisiones ni PRs de terceros: solo PRs creados por la cuenta en la ventana.

### 6.2 Inventario de entregables por familia

La siguiente tabla resume los proyectos con entregable o actividad verificada en la ventana.
“Periodo” significa **actividad dentro de sep–nov 2026**, no fecha de creación ni de término.
La visibilidad es la del repositorio al 2026-11-30; un repo privado puede tener una demo pública
y uno público puede estar incompleto. El stack sale del lenguaje primario de GitHub o, cuando no
hay lenguaje primario, de la descripción y los manifiestos locales.

| Proyecto | Qué es | Stack | Periodo | Visibilidad |
|---|---|---|---|---|
| Diké (`dike`) | Verificación de citas normativas chilenas con commitment Ed25519 offline | Python | sep–nov 2026 | Público |
| Diké Desk (`dike-desk`) | Agente que revisa la ley citada y muestra su trabajo inline | TypeScript | sep–nov 2026 | Público |
| Diké Shield (`dike-shield`) | Memoria cross-session y verificación de citas para el stack Diké | TypeScript | sep–nov 2026 | Público |
| Hermes Diké (`hermes-dike`) | Integración de Diké con Hermes Agent | JavaScript | sep–nov 2026 | Público |
| RepoCiv | Dashboard hex de workspaces de agentes: agentes como unidades y repos como ciudades | TypeScript + Python | sep–nov 2026 | Público |
| Graphium | Motor de grafos CSR bidireccional en Rust y visor 3D WebGL2 | Rust + WebGL2 | sep–nov 2026 | Privado |
| ADW Canvas | Editor visual de workflows de agentes con compilador determinista de especificaciones | TypeScript | sep–nov 2026 | Privado |
| VÍSPERA | Tácticas por turnos isométricas que corren enteras en el navegador | Web/JS, sin build | sep–nov 2026 | Privado |
| CARCOSA | Codificación del juego de mesa de Juan Páez y Cristóbal Muñoz; build publicado en itch.io | Python | sep–nov 2026 | Público |
| Mesa de rol | Motor d20 con estado persistente, visor web y herramientas CLI/MCP | Python | sep–nov 2026 | Público |
| Lastlight | Juego con Director de IA y loop de simulación | TypeScript/Node | sep–nov 2026 | Privado/local |
| Neural Creature Arena | Mascotas de vida artificial con redes neuronales que se crían y compiten | JavaScript/Python | sep–nov 2026 | Privado |
| ColonAI | Simulación de colonias con núcleo Rust y visor web | Rust + TypeScript | sep–nov 2026 | Privado |
| Teeworlds-rs | Clon de Teeworlds: cliente WASM y servidor autoritativo | Rust/WASM | sep–nov 2026 | Privado; espejo público `teeworlds-rs-public` |
| Orc-hold | Tower defense 3P/1P con simulación determinista y Three.js | TypeScript/Three.js | sep–nov 2026 | Privado |
| BabelSurvival | Survival de La Biblioteca de Babel sobre Unreal Engine 5.8 | C++/UE 5.8 | sep–nov 2026 | Privado |
| Singevery | Overlay de karaoke transparente para Windows y Linux | TypeScript | sep–nov 2026 | Público |
| Wow Forever | Guía offline de WoW Forever para Hermes Agent y plugin asociado | JavaScript | sep–nov 2026 | Público |
| Citation Nexus | Extensión Chrome MV3 y puente de agente para detectar y verificar citas | TypeScript | sep–nov 2026 | Público |
| Promptlint | Linter estático de seguridad para prompts: injection, exfiltración e instrucciones destructivas | Rust | sep–nov 2026 | Privado |
| Astronomy Lab | Minería de anomalías ZTF, Gaia DR3 y plate-solving para la Red de Eidos | Python | sep–nov 2026 | Privado |
| Formal Math Lab | Experimentos de matemática formal con Lean y ByT5 | Lean/ByT5 | sep–nov 2026 | Privado |
| KISS Discovery Engine | Exploración de soluciones en microVMs con evidencia verificable; hackatón | Python | sep–nov 2026 | Público |
| MCode Era Review | Informe de la era MiniMax Code y este complemento reproducible | Markdown/HTML/Python | sep–nov 2026 | Público |

No se listan todos los repos tocados: los 29 creados y los 48 con actividad incluyen repos
auxiliares, forks y esqueletos sin entregable propio. La lista completa está en
`docs/data/outside_mcode.json`, sección `github.repositories`.

### 6.3 Trabajo que no pasa por un arnés

El corte no incluye escritura manual fuera de repos, decisiones legales, revisión de terceros ni
gestión de cuentas. Tampoco incluye el tiempo de Cristóbal leyendo, corrigiendo o decidiendo. Esas
partes existen y son las que hacen que el volumen de tool calls no equivalga a producto terminado.

---

## 7. Reparto humano, autoría y verificación

### 7.1 Qué decidió y revisó el humano

- Fijó el alcance del informe y la ventana exacta.
- Decidió qué repositorios son públicos y cuáles privados; ninguna publicación se hizo por
  iniciativa autónoma.
- Revisó y aprobó los entregables antes de considerarlos parte del inventario.
- Definió los límites éticos y legales: no exponer datos de terceros, no publicar credenciales y
  no atribuir trabajo ajeno.
- Autorizó los PRs externos y mantuvo la decisión final sobre merges y visibilidad.

No hay una medida horaria de ese trabajo. El JSON no permite calcular “horas humanas” ni
“porcentaje de decisiones”; sería inventarlas.

### 7.2 Qué escribió la IA y qué se puede afirmar

La IA escribió código, documentación, tests, auditorías y borradores en los cinco arneses
medidos. También generó commits que quedaron bajo identidades distintas:

- 1.760 commits únicos en repos locales; 13 identidades de autor.
- 75 commits con trailer `Assisted-by` explícito: Claude Code 36, Devin 21, minimax-code 6,
  Hermes 5, mcode 4, OpenCode 3.
- Hay commits de Devin, GitHub Copilot, DAVI, Cobalt y dependabot conviviendo con commits de las
  identidades de Cristóbal. Las identidades de agente o bot suman **160 commits**: Cobalt 73,
  DAVI 38, Devin 23, GitHub Copilot 21, dependabot 4 y lexo-alpha 1.

**El trailer es voluntario y no cubre todo el trabajo asistido.** Un commit firmado por
“Grizaceo” puede contener código generado por un agente y no llevar trailer; un commit de Devin
puede incluir correcciones humanas. Por eso no se publica un porcentaje de líneas escritas por IA
ni un “aporte humano” derivado de Git. La única atribución defendible es la de los 75 trailers
explícitos y la de los 160 commits con identidad de agente o bot, que son cotas mínimas, no
totales.

### 7.3 Qué está verificado

- Las cinco cifras de mcode están fijadas por el JSON auditado y por `validation.ok`.
- Devin sale del informe hermano y de sus estadísticas, no de una reapertura de `sessions.db`.
- Hermes se leyó con SQLite en `mode=ro` y `PRAGMA query_only=ON`.
- GitHub se consultó en vivo y el JSON conserva el resultado agregado.
- El script tiene comprobaciones de igualdad para los totales de mcode, Devin, Hermes, Claude,
  OpenCode y Cursor.

### 7.4 Qué no está verificado

- El porcentaje de esfuerzo, horas o valor económico de cada arnés.
- La autoría línea a línea de cualquier repositorio.
- La completitud de Cursor y Claude Code en tiempo real: sus transcripts rotan y las cifras se
  fijan al corte auditado del 2026-11-28.
- La atribución por proyecto de Hermes, Claude y Cursor; sus fuentes no guardan un `cwd` fiable
  para cada tool call.
- La actividad de Antigravity/Gemini: la base local solo muestra una última actividad del
  2026-09-26, fuera de la ventana; no se usa como cero de uso, sino como fuente no atribuible.
- Las cifras preliminares de GitHub que circularon durante la auditoría (78 repos; 82/42/20 PRs)
  **no se reproducen** con la consulta live del 2026-11-30. Este documento publica la consulta
  actual (48 repos tocados; 130/12/2 PRs) y deja la discrepancia declarada en vez de forzar los
  números preliminares.

---

## 8. Límites, correcciones y reproducción

### 8.1 Límites de lectura

1. **Tool calls no es trabajo.** Un `read` de un archivo pequeño y una edición compleja cuentan
   igual. El 19,1 % de mcode mide volumen de llamadas, no dificultad ni calidad.
2. **Las sesiones no son comparables entre arneses.** mcode cuenta sesiones de producto; Hermes
   cuenta raíces con continuaciones; Claude y Cursor cuentan transcripts; OpenCode cuenta raíces.
3. **Los archivos no se suman.** 491 archivos de mcode y 3.372 de Devin pueden solaparse con los
   de cualquier otro arnés.
4. **La ventana de Devin es más corta.** Sus 85.103 calls no se reparten entre W39–W48.
5. **La fuente no es la persona.** El JSON agregado no contiene prompts, correos, tokens,
   transcripciones ni rutas personales; la lectura pública no permite reconstruir sesiones.

### 8.2 Correcciones documentadas

- **Claude Code:** el parser vivo ya no ve W44 porque los transcripts fueron rotados. Se fijaron
  las cifras auditadas y la comprobación viva se limita a W45–W48.
- **Cursor:** las expectativas iniciales de 37 sesiones y 501 calls se corrigieron a 33 sesiones,
  6.516 calls y 1.114 escrituras.
- **mcode:** “errores” se publica como 268 herramientas fallidas (suma de `failed`), no como
  número de sesiones en estado `error`.
- **OpenCode:** se añadieron los `session_part` de tipo `tool` y se deduplicaron contra
  `session_message`; sin eso se perdían llamadas.
- **GitHub:** la consulta live no reproduce la foto preliminar. Se conserva la consulta actual y
  se declara la diferencia; no se reescribe el pasado para hacer cuadrar el relato.

### 8.3 Cómo regenerar

Desde la raíz del repositorio:

```bash
python3 docs/scripts/outside_mcode.py \
  --output docs/data/outside_mcode.json
```

El script exige `gh` autenticado para la parte GitHub, abre las bases SQLite en solo lectura y no
modifica ninguna fuente. `--skip-github` sirve para probar el resto sin red; `--no-strict` permite
inspeccionar una corrida con checks fallidos, pero la entrega usa `validation.ok: true`.

Archivos de esta entrega:

- `docs/data/outside_mcode.json`: datos agregados y validación.
- `docs/scripts/outside_mcode.py`: minero reejecutable.
- `docs/TRABAJO_FUERA_DE_MCODE.md`: este informe.
- `docs/web/fuera-de-mcode.html`: fuente de la página independiente.
- `docs/web/dist/fuera-de-mcode.html`: copia generada por `build_web.py`.
- `docs/REPORTE_ERA_MCODE.md` §5.1: resumen enlazado al complemento.

### 8.4 Checklist de aceptación

- [x] Ventana fija y idéntica en todas las fuentes.
- [x] Cifras de mcode sin cambios: 55 / 7.600 / 491 / 268 / 18.
- [x] Devin citado solo desde `devin-max-review`: 315 / 85.103, subperiodo 13-oct → 13-nov.
- [x] Hermes limitado a la cohorte GUI: 55 raíces / 161 filas / 5.485 calls.
- [x] Claude, Cursor y OpenCode con sus cortes y definiciones declaradas.
- [x] Reparto humano/IA sin inventar porcentajes de autoría.
- [x] Sin prompts, correos, tokens, transcripciones ni rutas personales en el JSON.
- [x] README, README.es, `claims.json` y las demás secciones del informe mcode intactos.

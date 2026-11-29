<!-- vitrina:translation-of README.md sha256=b73084ac19d1f34933cf5128b9e7c41c8049215a11b162fe819fe95548b078b6 -->
# MiniMax Code, nueve semanas de trabajo real, medido

[English version](README.md) · Esta es la traducción; el original en inglés manda.

Lo que se ve cuando nueve semanas de trabajo de ingeniería con MiniMax Code se miden contra el propio almacén de sesiones del agente.

## Estado

Esto es un informe, no un producto. Cubre una ventana de trabajo real, y cada cifra de este repositorio se regenera desde el almacén local de sesiones con un único script de solo lectura.

| Medida | Valor | Se reproduce con |
|---|---|---|
| Ventana | 2026-09-27 → 2026-11-29 | `claims` |
| Sesiones de trabajo | 55 | `claims` |
| Prompts escritos por mí | 180 | `claims` |
| Tool calls ejecutadas | 7.600 | `claims` |
| Tool calls que terminaron en error | 268 | `errors` |
| Timeouts reales dentro de una sesión de trabajo | 0 | `errors` |
| Tool calls que no pudieron pedirme permiso | 21 | `errors` |
| Archivos distintos escritos o editados | 491 | `claims` |
| Días con al menos una sesión | 28 | `claims` |
| Sesiones de subagente | 26 | `claims` |
| Corridas en background terminadas bien | 721 de 776 | `claims` |
| Sesiones que registraron error de saldo insuficiente | 18 | `claims` |
| Sesiones terminadas por ese error | 15 | `claims` |

Dos hallazgos importan más que las sumas.

El arnés se mantuvo estable. Ninguna sesión de trabajo murió por un timeout. Veintiuna tool calls fallaron porque el host del runtime no pudo pedirme permiso, y casi todos los demás estados de error son salidas de shell con código distinto de cero. El que se repite es la herramienta `edit` rechazando un ancla vencida. El agente se recuperó de todos ellos sin que muriera ninguna sesión.

El saldo de la cuenta fue el corte duro. Dieciocho sesiones registraron `insufficient balance (1008)` y en quince de ellas ese error fue el estado terminal. El trabajo ya escrito en disco sobrevivió; la sesión no, y hubo que reabrirla con un prompt de continuación. Eso, y no el modelo, es lo que limitó las corridas largas.

## Cómo correrlo

El script de minería necesita Python 3.10 o superior y nunca escribe en el almacén que lee. MiniMax Code guarda su estado de runtime en un archivo SQLite dentro del directorio de datos de la app, `~/.minimax/v2/sqlite/runtime-state.sqlite` en Linux.

```bash
export MCODE_STORE=~/.minimax/v2/sqlite/runtime-state.sqlite
python3 docs/scripts/mcode_era.py claims --db "$MCODE_STORE"
python3 docs/scripts/mcode_era.py report --db "$MCODE_STORE" --out docs/data
```

`claims` imprime las cifras publicadas, `errors` imprime la taxonomía de fallos, `inventory` imprime el desglose por proyecto y por semana, y `report` reescribe los archivos de datos en `docs/data/`. El informe completo en español está en [`docs/REPORTE_ERA_MCODE.md`](docs/REPORTE_ERA_MCODE.md).

## Cómo funciona

Una sesión abre con un prompt, el modelo lee el repo y sus convenciones, y el trabajo corre con las herramientas de archivo y shell. Parte se reparte a subagentes y a las skills que calzan con la tarea. El agente verifica lo suyo y entrega. La carta de abajo es el flujo que siguieron las 55 sesiones, incluido el corte de saldo que termina una corrida.

Los números que hay detrás están en `docs/data/`: el inventario de sesiones, los contadores crudos y la taxonomía de fallos, todo regenerable con el script de arriba.

## Cómo se hizo

- **Decidido y revisado por mí (Cristóbal):** el alcance de la ventana, qué sesiones cuentan como trabajo y no como pruebas de humo, y el encuadre del límite de saldo como la fricción principal.
- **Escrito por la IA:** MiniMax Code, corriendo sobre MiniMax-M3.1-Flash, minó el almacén de sesiones, escribió `docs/scripts/mcode_era.py` y redactó este informe y su versión en inglés.
- **Comprobé:** cada cifra la regenera el script contra una copia del almacén local, y `claims.json` deja el comando que reproduce cada una.
- **Sin verificar:** leí títulos y contadores de sesión, no cada transcripción línea por línea. La atribución de una sesión a un entregable publicado es mi lectura de los títulos, no un vínculo comprobado por máquina.

Las transcripciones no se publican. El inventario enlaza las sesiones por identificador, así los conteos se pueden rastrear sin publicar la conversación.

## Límites

- Las horas de sesión incluyen paralelismo e inactividad. Son una cota superior, no tiempo humano.
- El almacén no guarda costo de tokens ni de créditos por sesión, así que el costo aparece aquí como un hecho, el error de saldo, y no como una medición.
- La tasa de error cuenta tool calls que devolvieron estado de error. Casi todas fueron salidas con código distinto de cero de comandos que podían fallar, así que la tasa exagera las veces en que el agente quedó atascado.
- Una persona, una cuenta, una familia de modelos, una ventana. Son conteos de uso, no un benchmark del modelo contra otros.

## Lo que me gustaría que el equipo supiera

- El error de saldo es lo único que realmente cortó el trabajo largo. Una sesión que muere con `50110` en medio de una auditoría pierde el hilo, y la siguiente sesión arranca otra vez desde el prompt.
- La herramienta `edit` exige coincidencia exacta, y su mensaje de error dice que el archivo pudo cambiar desde la lectura. El mensaje acertó en todos los casos que revisé, pero cuesta una lectura extra recuperarse.
- El agente consumió ocho skills publicadas y no escribió ninguna. Lee bien un `SKILL.md` y no redacta uno, y ese es un hueco que convendría cerrar si se espera que los partners publiquen los suyos.
- Las sesiones corrieron con una ventana de contexto de 512.000 tokens, y algunas con 1.000.000. Las sesiones largas que llegaron a 578 mensajes conservaron el contexto.

El detalle, con el desglose por proyecto y la lista honesta de lo que salió mal, está en [`docs/REPORTE_ERA_MCODE.md`](docs/REPORTE_ERA_MCODE.md).

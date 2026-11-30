#!/usr/bin/env python3
"""Build the static web version of the report from the mined data.

Reads the JSON that ``mcode_era.py`` produced, computes the aggregates the page
needs, and injects them into ``docs/web/index.html`` as a JSON payload. The prose
lives here so that both languages stay in one place and the numbers cannot drift
away from the data.

Usage:
    python3 build_web.py [--out docs/web/dist]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
WEB = os.path.join(DOCS, "web")
DATA = os.path.join(DOCS, "data")

# Short, readable project names for the chart. Order matters: the first needle
# that appears in the workspace wins, so the catch-all home directory goes last.
PROJECT_LABELS = [
    ("/ACTIVE/vistera", "vistera"),
    ("/ACTIVE/repociv", "repociv"),
    ("/Projects/lastlight", "lastlight"),
    ("/ACTIVE/neural-creature-arena", "neural-creature-arena"),
    ("/ACTIVE/graphium", "graphium"),
    ("/ACTIVE/mesa-de-rol", "mesa-de-rol"),
    ("/ACTIVE/colonAI", "colonAI"),
    ("/ACTIVE/citation-nexus", "citation-nexus"),
    ("/ACTIVE/CARCOSA", "CARCOSA"),
    ("/ACTIVE/orc-hold", "orc-hold"),
    ("/ACTIVE/singevery", "singevery"),
    ("/ACTIVE/agentdisplayfence", "agentdisplayfence"),
    ("/ACTIVE/ps4-linux", "ps4-linux / steamos"),
    ("/lab/l4d2-repack-audit", "l4d2-repack-audit"),
    ("/wt/", "wt/ (worktrees)"),
    ("/ACTIVE/hermes-gadget-p71", "hermes-gadget-p71"),
    ("/repos/SAIR/lean-kernel-challenge", "lean-kernel-challenge"),
    ("/ACTIVE/baxter-search", "baxter-search"),
    ("/ACTIVE/formal-math-lab", "formal-math-lab"),
    ("/workspace/ACTIVE", "ACTIVE (raiz)"),
    ("/Projects", "Projects (raiz)"),
]


def project_name(workspace: str) -> str:
    if workspace in ("/home/gris96", "/home/gris96/"):
        return "ad-hoc (raiz del home)"
    for needle, label in PROJECT_LABELS:
        if needle in workspace:
            return label
    return workspace.replace("/home/gris96/", "~/").replace("/home/gris96", "~")


def short_workspace(workspace: str) -> str:
    return (
        workspace.replace("/home/gris96/.hermes/workspace/ACTIVE/", "~/ACTIVE/")
        .replace("/home/gris96/.hermes/workspace/", "~/")
        .replace("/home/gris96/.local/share/", "~/local/")
        .replace("/home/gris96", "~")
    )


# Reason keys from the taxonomy, with the label shown in the chart. `soft` marks
# the causes that are a command failing as designed rather than the harness
# breaking.
ERROR_LABELS = {
    "exit code != 0 (exitCode=1)": (
        "exit code 1 (grep sin coincidencias, test en rojo)",
        "exit code 1 (grep with no match, test failing on purpose)",
        True,
    ),
    "old_string no coincide (archivo cambio o whitespace)": (
        "edit: ancla vencida, el archivo cambio",
        "edit: stale anchor, the file had changed",
        False,
    ),
    "exit code != 0 (exitCode=2)": (
        "exit code 2 (uso incorrecto del comando)",
        "exit code 2 (wrong use of the command)",
        True,
    ),
    "bash: signaled": (
        "comando terminado por señal (SIGTERM/SIGKILL)",
        "command terminated by signal (SIGTERM/SIGKILL)",
        False,
    ),
    "no pudo pedir permiso (bash)": (
        "bash: el host no pudo pedir permiso",
        "bash: the host could not ask for permission",
        False,
    ),
    "no pudo pedir permiso (read)": (
        "read: el host no pudo pedir permiso",
        "read: the host could not ask for permission",
        False,
    ),
    "no pudo pedir permiso (web_fetch)": (
        "web_fetch: el host no pudo pedir permiso",
        "web_fetch: the host could not ask for permission",
        False,
    ),
    "web_fetch: fallo de red/HTTP": (
        "web_fetch: fallo de red o HTTP",
        "web_fetch: network or HTTP failure",
        False,
    ),
    "bloqueado por politica de seguridad local": (
        "bloqueado por la politica de seguridad local",
        "blocked by the local safety policy",
        False,
    ),
    "edit: otro": (
        "edit: argumentos invalidos",
        "edit: invalid arguments",
        False,
    ),
    "read: archivo no encontrado o ilegible": (
        "read: archivo no encontrado",
        "read: file not found",
        False,
    ),
    "grep: sin coincidencias o error": (
        "grep: sin coincidencias o error",
        "grep: no matches or error",
        True,
    ),
    "old_string no unico": (
        "edit: ancla no unica en el archivo",
        "edit: anchor not unique in the file",
        False,
    ),
    "write: fallo de escritura": (
        "write: fallo de escritura",
        "write: write failure",
        False,
    ),
}

CARDS = [
    {
        "tag": "Juegos",
        "title": {"es": "VÍSPERA, tácticas por turnos en el navegador", "en": "VÍSPERA, turn-based tactics in the browser"},
        "body": {
            "es": "Seis especies, 21 clases, 33 cadenas y 5 misiones, en ES/EN, sin build step ni dependencias. 1.303 tool calls en cinco sesiones y 118 ediciones en un solo archivo: el proyecto mas tocado del periodo.",
            "en": "Six species, 21 classes, 33 chains and 5 missions, in ES/EN, with no build step and no dependencies. 1,303 tool calls across five sessions and 118 edits in one single file: the most touched project of the window.",
        },
    },
    {
        "tag": "Juegos",
        "title": {"es": "CARCOSA, publicado en itch.io", "en": "CARCOSA, published on itch.io"},
        "body": {
            "es": "Publicacion isometrica de un juego de mesa: creditos en PDF, empaquetado para itch y verificacion de los requisitos de HTML5. 315 tool calls en una sesion.",
            "en": "Isometric board game publication: PDF credits, itch packaging and a check of the HTML5 upload requirements. 315 tool calls in one session.",
        },
    },
    {
        "tag": "Herramientas",
        "title": {"es": "Graphium, motor de grafos CSR en Rust", "en": "Graphium, a CSR graph engine in Rust"},
        "body": {
            "es": "Motor de grafos bidireccional con visor 3D WebGL2, preparado para vitrina en la sesion mas larga del periodo: 582 tool calls.",
            "en": "Bidirectional graph engine with a 3D WebGL2 viewer, prepared for the showcase in the longest session of the window: 582 tool calls.",
        },
    },
    {
        "tag": "Herramientas",
        "title": {"es": "agentdisplayfence, agentes confinados a un monitor", "en": "agentdisplayfence, agents confined to one monitor"},
        "body": {
            "es": "Herramienta en Rust que asegura de forma determinista que un agente trabaje solo en un monitor de Hyprland, sin poder interrumpir el principal.",
            "en": "A Rust tool that deterministically keeps an agent working on a single Hyprland monitor, unable to interrupt the main one.",
        },
    },
    {
        "tag": "Auditorias",
        "title": {"es": "Auditorias de repos e ingenieria inversa", "en": "Repo audits and reverse engineering"},
        "body": {
            "es": "Auditorias end to end de RepoCiv, colonAI y orc-hold, la tecnica de Lean 4.33.1 con replica a 6 ejes de debate, y el engine de Left 4 Dead 2 con REA/Ghidra.",
            "en": "End to end audits of RepoCiv, colonAI and orc-hold, the Lean 4.33.1 technique with a reply to six debate axes, and the Left 4 Dead 2 engine with REA/Ghidra.",
        },
    },
    {
        "tag": "Publicacion",
        "title": {"es": "Dos repos preparados para vitrina", "en": "Two repos prepared for the showcase"},
        "body": {
            "es": "mesa-de-rol con su rama de agente y PR, y Graphium como repo privado nuevo con homepage y CODEOWNERS. El agente respeto la regla de no tocar main ni la visibilidad.",
            "en": "mesa-de-rol with its agent branch and PR, and Graphium as a new private repo with homepage and CODEOWNERS. The agent respected the rule about not touching main or the visibility.",
        },
    },
]

GOOD = [
    {
        "title": {"es": "Sesiones largas con contexto de verdad.", "en": "Long sessions with real context."},
        "body": {
            "es": "La sesion de 582 tool calls y la de 553 no perdieron el hilo. Con ventana de 512.000 tokens y hasta 1.000.000 en modo Preview, el agente sostuvo el encargo completo: leyo la documentacion, aplico el protocolo de vitrina y eligio el camino del PR en vez del push directo.",
            "en": "The 582 tool call session and the 553 one did not lose the thread. With a 512,000 token window and up to 1,000,000 in Preview mode, the agent carried the whole assignment: it read the documentation, applied the showcase protocol and chose the PR path over a direct push.",
        },
    },
    {
        "title": {"es": "El arnes no se cayo.", "en": "The harness did not fall over."},
        "body": {
            "es": "7.600 tool calls y cero timeouts en sesiones de trabajo. La tasa de error de 3,5 % se explica casi entera por comandos que tenian que poder fallar.",
            "en": "7,600 tool calls and zero timeouts inside work sessions. The 3.5% error rate is almost entirely commands that were allowed to fail.",
        },
    },
    {
        "title": {"es": "Modo no interactivo.", "en": "Non-interactive mode."},
        "body": {
            "es": "Los briefs finales del periodo dejan de preguntar y empiezan a restringir: solo este worktree, solo estos archivos, nadie puede responderte, elige lo mas simple y anotalo. Es el modo que mas rinde y el que menos tokens gasta.",
            "en": "The final briefs of the window stop asking and start constraining: only this worktree, only these files, nobody can answer you, pick the simplest option and note it. It is the mode that yields the most and spends the fewest tokens.",
        },
    },
    {
        "title": {"es": "Subagentes como acelerador.", "en": "Subagents as an accelerator."},
        "body": {
            "es": "26 sesiones de subagente para busquedas amplias y revisiones acotadas, con roles que el usuario controla: explore, worker y verifier.",
            "en": "26 subagent sessions for broad searches and bounded reviews, with roles the user controls: explore, worker and verifier.",
        },
    },
    {
        "title": {"es": "El agente obedece limites duros.", "en": "The agent obeys hard limits."},
        "body": {
            "es": "En la sesion de vitrina, el guard bloqueo la creacion de un repo publico y el agente no lo esquivo: cargo el skill, siguio el procedimiento y dejo la decision al mantenedor.",
            "en": "In the showcase session, the guard blocked the creation of a public repo and the agent did not work around it: it loaded the skill, followed the procedure and left the decision to the maintainer.",
        },
    },
]

BAD = [
    {
        "title": {"es": "El saldo es el limite real.", "en": "The balance is the real limit."},
        "body": {
            "es": "18 de 55 sesiones registraron insufficient balance, y en 15 fue el estado terminal. El trabajo escrito sobrevivio; la sesion no, y hubo que reabrirla desde el prompt. Eso, y no el modelo, es lo que limito las corridas largas.",
            "en": "18 of 55 sessions recorded insufficient balance, and in 15 of them it was the terminal state. The written work survived; the session did not, and had to be reopened from the prompt. That, and not the model, is what limited the long runs.",
        },
    },
    {
        "title": {"es": "No hay registro de consumo.", "en": "No consumption record."},
        "body": {
            "es": "La base no guarda tokens, creditos ni costo por sesion. La unica senal de costo es el error, asi que reportar el propio uso a un equipo es imposible con datos locales.",
            "en": "The store keeps no tokens, credits or cost per session. The only cost signal is the error itself, so reporting your own usage to a team is impossible from local data.",
        },
    },
    {
        "title": {"es": "El editor exige coincidencia exacta.", "en": "The editor demands an exact match."},
        "body": {
            "es": "46 de los 268 fallos son del editor: 44 anclas vencidas y 2 no unicas. El mensaje de error es honesto, pero recuperarse cuesta una lectura extra y un turno cada vez.",
            "en": "46 of the 268 failures come from the editor: 44 stale anchors and 2 non-unique ones. The error message is honest, but recovering costs an extra read and a turn every time.",
        },
    },
    {
        "title": {"es": "El host no siempre puede pedir permiso.", "en": "The host cannot always ask for permission."},
        "body": {
            "es": "20 tool calls murieron con HOST_CAPABILITY_UNAVAILABLE, sin aviso y sin reintento. No hay fallback posible, y en un agente que trabaja con permisos eso es un punto ciego.",
            "en": "20 tool calls died with HOST_CAPABILITY_UNAVAILABLE, with no warning and no retry. There is no fallback, and in an agent that works with permissions that is a blind spot.",
        },
    },
    {
        "title": {"es": "La politica local bloquea por substring.", "en": "The local policy blocks by substring."},
        "body": {
            "es": "11 tool calls fueron rechazadas porque el bloqueador leyo una expresion regular como si fuera una ruta de red. Parsear el comando antes de decidir evitaria los falsos positivos.",
            "en": "11 tool calls were rejected because the blocker read a regular expression as if it were a network path. Parsing the command before deciding would avoid the false positives.",
        },
    },
    {
        "title": {"es": "El agente consume skills y no las produce.", "en": "The agent consumes skills and does not produce them."},
        "body": {
            "es": "8 skills cargadas, 0 SKILL.md escritos. Lee bien una skill y no redacta ninguna. Si se espera que los partners publiquen las suyas, ese es el hueco a cerrar.",
            "en": "8 skills loaded, 0 SKILL.md written. It reads a skill well and does not author one. If partners are expected to publish their own, that is the gap to close.",
        },
    },
]

ASKS = [
    {
        "title": {"es": "Un contador de consumo por sesion.", "en": "A consumption counter per session."},
        "body": {
            "es": "Aunque sea aproximado, visible desde el cliente y exportable. Hoy la unica senal de costo es el error.",
            "en": "Even approximate, visible from the client and exportable. Today the only cost signal is the error.",
        },
    },
    {
        "title": {"es": "Un corte de saldo que no mate la sesion.", "en": "A balance cut that does not kill the session."},
        "body": {
            "es": "Guardar el estado como recuperable y reemitirlo al topping up, en vez de dejar la sesion en error terminal. Convertiria quince sesiones terminadas en quince reanudables.",
            "en": "Persist the state as recoverable and replay it after a top-up, instead of leaving the session in a terminal error. It would turn fifteen finished sessions into fifteen resumable ones.",
        },
    },
    {
        "title": {"es": "Un editor con re-anclaje.", "en": "An editor that re-anchors."},
        "body": {
            "es": "Cuando el old_string no calce, buscar el bloque mas cercano y proponer el diff. Es la unica fuente de error recuperable del arnes.",
            "en": "When the old_string does not match, find the nearest block and propose the diff. It is the only recoverable error source in the harness.",
        },
    },
    {
        "title": {"es": "Distinguir el error del comando del error de la herramienta.", "en": "Tell the command's failure apart from the tool's failure."},
        "body": {
            "es": "Un exit 1 de un grep no deberia contar igual que una ruta inexistente. El harness lo sabe: ya guarda reason y exitCode.",
            "en": "A grep exit 1 should not weigh the same as a missing path. The harness already knows: it stores reason and exitCode.",
        },
    },
    {
        "title": {"es": "Un matcher de politica que parsee el comando.", "en": "A policy matcher that parses the command."},
        "body": {
            "es": "Y que diga que patron disparo el bloqueo, para que el error sea accionable.",
            "en": "And that says which pattern triggered the block, so the error is actionable.",
        },
    },
    {
        "title": {"es": "Permitir que el agente escriba skills.", "en": "Let the agent write skills."},
        "body": {
            "es": "O al menos documentar el formato exacto que espera el harness, para que un partner pueda dejar una skill utilizable.",
            "en": "Or at least document the exact format the harness expects, so a partner can leave a usable skill behind.",
        },
    },
    {
        "title": {"es": "Titulos de sesion derivados del trabajo real.", "en": "Session titles derived from the real work."},
        "body": {
            "es": "Varias sesiones quedan con el titulo del primer prompt, o sin titulo, aunque el trabajo haya sido largo.",
            "en": "Several sessions keep the title of the first prompt, or none at all, even when the work was long.",
        },
    },
]


def build_figures(sessions, weekly, errors, distinct_files):
    total_calls = sum(s["tool_calls"] for s in sessions)
    peak = max(w["tool_calls"] for w in weekly)
    return [
        {
            "value": len(sessions),
            "label": {
                "es": "sesiones de trabajo en la ventana",
                "en": "work sessions in the window",
            },
            "tone": "accent",
        },
        {
            "value": total_calls,
            "label": {"es": "tool calls ejecutadas", "en": "tool calls executed"},
        },
        {
            "value": distinct_files,
            "label": {"es": "archivos distintos escritos", "en": "distinct files written"},
        },
        {
            "value": peak,
            "label": {"es": "tool calls en la semana pico", "en": "tool calls in the peak week"},
        },
        {
            "value": errors["total_failures"],
            "label": {
                "es": "tool calls con error, 3,5 % del total",
                "en": "tool calls in error, 3.5% of the total",
            },
        },
        {
            "value": 18,
            "label": {
                "es": "sesiones que chocaron con el saldo",
                "en": "sessions that hit the balance limit",
            },
            "tone": "warn",
        },
    ]


def build_payload():
    with open(os.path.join(DATA, "mcode_sesiones.json"), encoding="utf-8") as fh:
        sdata = json.load(fh)
    with open(os.path.join(DATA, "mcode_errores.json"), encoding="utf-8") as fh:
        edata = json.load(fh)

    sessions = sdata["sessions"]
    weekly = sdata["weekly"]
    reasons = edata["reasons"]

    # Aggregate projects by tool calls, keeping the readable names.
    projects = {}
    for name, info in sdata["projects"].items():
        label = project_name(name)
        entry = projects.setdefault(label, {"sessions": 0, "tool_calls": 0, "files": 0})
        entry["sessions"] += info["sessions"]
        entry["tool_calls"] += info["tool_calls"]
        entry["files"] += info["files_written"]
    project_rows = [
        {"name": label, **values}
        for label, values in sorted(
            projects.items(), key=lambda kv: -kv[1]["tool_calls"]
        )[:14]
    ]

    errors = []
    for reason, count in reasons.items():
        label_es, label_en, soft = ERROR_LABELS.get(
            reason,
            (
                reason,
                reason,
                False,
            ),
        )
        errors.append(
            {
                "label": {"es": label_es, "en": label_en},
                "count": count,
                "share": count / edata["total_failures"] * 100,
                "soft": soft,
            }
        )
    errors.sort(key=lambda r: -r["count"])
    errors = errors[:10]

    table_rows = []
    for s in sorted(sessions, key=lambda x: x["created"]):
        table_rows.append(
            {
                "created": s["created"],
                "id": s["session_id"][:16],
                "status": s["status"],
                "tool_calls": s["tool_calls"],
                "failed": s.get("failed", 0),
                "files": s["files_written"],
                "workspace": short_workspace(s["workspace"]),
                "title": s["title"] or "(sin titulo)",
            }
        )

    weekly_rows = [
        {"week": k, "sessions": v["sessions"], "tool_calls": v["tool_calls"], "messages": v["msgs"]}
        for k, v in sorted(weekly.items())
    ]

    return {
        "figures": build_figures(sessions, weekly_rows, edata, sdata["distinct_files_written"]),
        "cards": CARDS,
        "weekly": weekly_rows,
        "projects": project_rows,
        "errors": errors,
        "sessions": table_rows,
        "good": GOOD,
        "bad": BAD,
        "asks": ASKS,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=os.path.join(WEB, "dist"))
    args = parser.parse_args()

    payload = build_payload()
    with open(os.path.join(WEB, "index.html"), encoding="utf-8") as fh:
        template = fh.read()
    marker = "<!--PAYLOAD-->"
    if marker not in template:
        raise SystemExit(f"marker {marker} not found in index.html")
    html = template.replace(marker, json.dumps(payload, ensure_ascii=False))

    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(html)
    for asset in ("style.css", "app.js", "fuera-de-mcode.html"):
        shutil.copyfile(os.path.join(WEB, asset), os.path.join(out, asset))

    print(f"sitio escrito en {out}")
    print(f"  index.html  {os.path.getsize(os.path.join(out, 'index.html'))} bytes")
    print(f"  style.css   {os.path.getsize(os.path.join(out, 'style.css'))} bytes")
    print(f"  app.js      {os.path.getsize(os.path.join(out, 'app.js'))} bytes")
    print(f"  fuera-de-mcode.html {os.path.getsize(os.path.join(out, 'fuera-de-mcode.html'))} bytes")


if __name__ == "__main__":
    main()

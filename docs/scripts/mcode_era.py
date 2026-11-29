#!/usr/bin/env python3
"""Mine a MiniMax Code local session store and print the figures used by this report.

Read-only by construction: the database is opened with ``mode=ro`` and the script
never writes to it. The runtime keeps its session store in a SQLite file inside the
app's own data directory; the README says where to find it. Point ``--db`` at a copy
if you prefer not to open the live store.

Usage
-----
    python3 mcode_era.py inventory --db PATH
    python3 mcode_era.py errors   --db PATH
    python3 mcode_era.py claims   --db PATH
    python3 mcode_era.py report   --db PATH --out docs/data

Every figure quoted in ``README.md`` comes from ``claims``; the ``command`` field
of each claim is the invocation that reproduces it.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import sqlite3
import sys

# The MiniMax Code runtime store is a SQLite database that lives inside the
# app's own data directory. Its exact location depends on the install, so the
# path is always passed in explicitly with --db rather than guessed here.
DEFAULT_DB = ""

# A "root conversation" is a session the user opened directly: no parent, and a
# conversational kind. Subagent sessions carry a parent_session_id and are
# counted separately.
CONVERSATION_KINDS = ("conversation", "channel", "cron")


def jload(raw):
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return {}


def connect(db_path):
    if not os.path.exists(db_path):
        sys.exit(f"database not found: {db_path}")
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def load_sessions(con):
    rows = con.execute("SELECT * FROM local_runtime_sessions").fetchall()
    sessions = [dict(r) for r in rows]
    roots = [
        s
        for s in sessions
        if not s.get("parent_session_id")
        and s.get("session_kind") in CONVERSATION_KINDS
    ]
    subs = [s for s in sessions if s.get("parent_session_id")]
    return sessions, roots, subs


def load_messages(con):
    rows = con.execute(
        "SELECT session_id, role, created_at_ms, data_json "
        "FROM local_runtime_message_rows ORDER BY session_id, id"
    ).fetchall()
    by_session = collections.defaultdict(list)
    for r in rows:
        by_session[r["session_id"]].append(r)
    return by_session


def tool_calls(message_row):
    """Yield (tool_name, status, args) for every tool call in one message."""
    data = jload(message_row["data_json"])
    for call in data.get("tool_calls") or []:
        yield (
            call.get("tool_name") or "?",
            call.get("tool_call_status"),
            jload(call.get("tool_call_args") or "{}"),
        )


def ts(ms):
    if not ms:
        return ""
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M")


def week(ms):
    if not ms:
        return ""
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%G-W%V")


# --------------------------------------------------------------------------- #
# inventory
# --------------------------------------------------------------------------- #


def cmd_inventory(args):
    con = connect(args.db)
    _, roots, subs = load_sessions(con)
    by_session = load_messages(con)

    projects = collections.defaultdict(
        lambda: {"sessions": 0, "tool_calls": 0, "files": set(), "msgs": 0, "user_msgs": 0,
                 "titles": [], "first": None, "last": None, "errors": 0}
    )
    weekly = collections.defaultdict(lambda: {"sessions": 0, "tool_calls": 0, "msgs": 0})
    tools = collections.Counter()
    models = collections.Counter()
    per_session = []

    for s in roots:
        sid = s["session_id"]
        msgs = by_session.get(sid, [])
        ws = s.get("workspace_dir") or "(home)"
        p = projects[ws]
        p["sessions"] += 1
        p["msgs"] += len(msgs)
        if s.get("title"):
            p["titles"].append(s["title"])
        created = s.get("created_at_ms") or 0
        if created:
            p["first"] = min(p["first"] or created, created)
            p["last"] = max(p["last"] or created, created)
        if s.get("status") == "error":
            p["errors"] += 1

        extra = jload(s.get("extra_data_json") or "{}")
        model = extra.get("effectiveModel") or "?"
        models[model] += 1

        n_tool = 0
        n_user = 0
        n_fail = 0
        wk = week(created)
        weekly[wk]["sessions"] += 1
        weekly[wk]["msgs"] += len(msgs)

        for m in msgs:
            if m["role"] == "user":
                n_user += 1
            for name, _status, targs in tool_calls(m):
                n_tool += 1
                tools[name] += 1
                weekly[wk]["tool_calls"] += 1
                if _status == 3:
                    n_fail += 1
                if name in ("write", "edit"):
                    path = targs.get("file_path") or targs.get("path")
                    if path:
                        p["files"].add(path)
        p["tool_calls"] += n_tool
        p["user_msgs"] += n_user

        per_session.append(
            {
                "session_id": sid,
                "created": ts(created),
                "week": wk,
                "workspace": ws,
                "title": s.get("title") or "",
                "status": s.get("status"),
                "error_code": s.get("error_code"),
                "error_message": (s.get("error_message") or "").strip(),
                "model": model,
                "context_window": extra.get("effectiveModelContextWindow"),
                "messages": len(msgs),
                "user_messages": n_user,
                "tool_calls": n_tool,
                "failed": n_fail,
                "files_written": len(
                    {
                        (a.get("file_path") or a.get("path"))
                        for m in msgs
                        for name, _s, a in tool_calls(m)
                        if name in ("write", "edit") and (a.get("file_path") or a.get("path"))
                    }
                ),
            }
        )

    print("=" * 78)
    print("INVENTARIO DE SESIONES — MiniMax Code")
    print("=" * 78)
    print(f"sesiones raiz:            {len(roots)}")
    print(f"sesiones de subagente:    {len(subs)}")
    print(f"mensajes:                 {sum(len(v) for v in by_session.values())}")
    print(f"tool calls:               {sum(tools.values())}")
    print(f"archivos distintos escritos:{len({f for p in projects.values() for f in p['files']})}")
    print()
    print("por proyecto (tool calls):")
    for ws, p in sorted(projects.items(), key=lambda kv: -kv[1]["tool_calls"]):
        print(
            f"  {p['tool_calls']:>5} tc | {p['sessions']:>2} ses | {len(p['files']):>4} archivos "
            f"| {ws}"
        )
    print()
    print("por semana:")
    for wk in sorted(weekly):
        v = weekly[wk]
        print(f"  {wk}: {v['sessions']:>2} ses {v['tool_calls']:>5} tc {v['msgs']:>5} msgs")
    print()
    print("modelos:")
    for model, n in models.most_common():
        print(f"  {n:>3}  {model}")
    print()
    print("herramientas:")
    for name, n in tools.most_common():
        print(f"  {n:>5}  {name}")

    if args.json:
        distinct_files = {f for p in projects.values() for f in p["files"]}
        out = {
            "distinct_files_written": len(distinct_files),
            "projects": {
                ws: {
                    "sessions": p["sessions"],
                    "tool_calls": p["tool_calls"],
                    "files_written": len(p["files"]),
                    "messages": p["msgs"],
                    "first": ts(p["first"]),
                    "last": ts(p["last"]),
                    "titles": sorted(set(p["titles"])),
                }
                for ws, p in projects.items()
            },
            "weekly": dict(weekly),
            "tools": dict(tools),
            "models": dict(models),
            "sessions": per_session,
        }
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print(f"\nJSON escrito en {args.json}")


# --------------------------------------------------------------------------- #
# errors
# --------------------------------------------------------------------------- #


def classify(tool, status, result):
    """Map a failed tool call to a human-readable reason.

    The harness stores the failure reason in ``details.execution`` for shell
    commands and in the message text for the file tools. The capability marker
    is matched as a phrase, not as a bare token: a command whose output happens
    to mention the token is not a capability failure.
    """
    details = result.get("details") or {}
    execution = details.get("execution") or {}
    text = " ".join(
        c.get("text", "") for c in (result.get("content") or []) if isinstance(c, dict)
    )
    no_permission = "cannot prompt for permission" in text

    if tool == "bash":
        if no_permission:
            return "no pudo pedir permiso (bash)"
        if execution.get("reason") == "exited":
            return f"exit code != 0 (exitCode={execution.get('exitCode')})"
        if execution.get("reason") == "timeout":
            return "timeout real (deadline del comando)"
        if "Permission denied" in text or "Blocked" in text:
            return "bloqueado por politica de seguridad local"
        return f"bash: {execution.get('reason') or execution.get('status') or 'otro'}"
    if tool == "edit":
        if "Could not find the exact text" in text:
            return "old_string no coincide (archivo cambio o whitespace)"
        if "occurrences of the text" in text:
            return "old_string no unico"
        if "has changed since" in text:
            return "archivo cambio desde la lectura"
        return "edit: otro"
    if tool == "read":
        if no_permission:
            return "no pudo pedir permiso (read)"
        return "read: archivo no encontrado o ilegible"
    if tool == "grep":
        return "grep: sin coincidencias o error"
    if tool == "web_fetch":
        if no_permission:
            return "no pudo pedir permiso (web_fetch)"
        return "web_fetch: fallo de red/HTTP"
    if tool == "write":
        return "write: fallo de escritura"
    if tool == "task":
        return "task: fallo de subagente"
    return f"{tool}: otro"


def cmd_errors(args):
    con = connect(args.db)
    _, roots, _subs = load_sessions(con)
    if args.all_sessions:
        rows = con.execute(
            "SELECT session_id, data_json FROM local_runtime_message_rows"
        ).fetchall()
    else:
        # Default: the same population the other commands report on, so the
        # numbers in the report add up.
        root_ids = {s["session_id"] for s in roots}
        rows = [
            r
            for r in con.execute(
                "SELECT session_id, data_json FROM local_runtime_message_rows"
            ).fetchall()
            if r["session_id"] in root_ids
        ]
    reasons = collections.Counter()
    by_tool = collections.defaultdict(collections.Counter)
    total = 0

    for row in rows:
        data = jload(row["data_json"])
        for call in data.get("tool_calls") or []:
            if call.get("tool_call_status") != 3:
                continue
            tool = call.get("tool_name") or "?"
            result = jload(call.get("tool_call_result_data") or "{}")
            reason = classify(tool, call.get("tool_call_status"), result)
            reasons[reason] += 1
            by_tool[tool][reason] += 1
            total += 1

    scope = "todas las sesiones" if args.all_sessions else "solo sesiones de trabajo"
    print("=" * 78)
    print(f"TAXONOMIA DE FALLOS DE TOOL CALLS ({scope})")
    print("=" * 78)
    print(f"total de tool calls con estado de error: {total}")
    print()
    for reason, n in reasons.most_common():
        print(f"  {n:>4} ({n / total * 100:>5.1f}%)  {reason}")
    print()
    for tool, counter in sorted(by_tool.items()):
        print(f"  {tool}: {dict(counter)}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "total_failures": total,
                    "reasons": dict(reasons),
                    "by_tool": {k: dict(v) for k, v in by_tool.items()},
                },
                fh,
                ensure_ascii=False,
                indent=1,
            )
        print(f"\nJSON escrito en {args.json}")


# --------------------------------------------------------------------------- #
# claims
# --------------------------------------------------------------------------- #


def cmd_claims(args):
    """Print every figure quoted in the README, with the command that reproduces it."""
    con = connect(args.db)
    _, roots, subs = load_sessions(con)
    by_session = load_messages(con)

    tools = collections.Counter()
    calls = 0
    failures = 0
    files = set()
    messages = 0
    user_msgs = 0
    balance_errors = 0
    balance_terminal = 0
    models = collections.Counter()
    window_first = None
    window_last = None
    active_days = set()
    session_hours = 0.0
    skills_written = set()
    skills_loaded = collections.Counter()
    subagents = collections.Counter()
    weekly = collections.defaultdict(int)
    peak_week = ("", 0)

    for s in roots:
        sid = s["session_id"]
        msgs = by_session.get(sid, [])
        messages += len(msgs)
        created = s.get("created_at_ms") or 0
        if created:
            window_first = min(window_first or created, created)
            window_last = max(window_last or created, created)
            active_days.add(datetime.datetime.fromtimestamp(created / 1000).date())
        session_hours += max(0, (s.get("updated_at_ms") or created) - created) / 3_600_000

        extra = jload(s.get("extra_data_json") or "{}")
        models[extra.get("effectiveModel") or "?"] += 1

        err = (s.get("error_message") or "")
        if "insufficient balance" in err:
            balance_errors += 1
            if s.get("status") == "error":
                balance_terminal += 1

        for m in msgs:
            if m["role"] == "user":
                user_msgs += 1
            for name, status, targs in tool_calls(m):
                calls += 1
                tools[name] += 1
                if status == 3:
                    failures += 1
                if name in ("write", "edit"):
                    path = targs.get("file_path") or targs.get("path")
                    if path:
                        files.add(path)
                        if path.endswith("SKILL.md"):
                            skills_written.add(path)
                elif name == "skill":
                    skills_loaded[targs.get("name") or "?"] += 1
                elif name == "task":
                    subagents[targs.get("agent_name") or "?"] += 1

        wk = week(created)
        weekly[wk] += 1

    for wk, n in weekly.items():
        if n > peak_week[1]:
            peak_week = (wk, n)

    bg_total = bg_ok = 0
    try:
        for row in con.execute(
            "SELECT status FROM local_runtime_background_tasks"
        ).fetchall():
            bg_total += 1
            if row["status"] == "succeeded":
                bg_ok += 1
    except sqlite3.Error:
        pass

    rows = [
        ("sesiones de trabajo", len(roots), "inventory"),
        ("mensajes", messages, "inventory"),
        ("mensajes de usuario", user_msgs, "inventory"),
        ("tool calls", calls, "inventory"),
        ("tool calls con error", failures, "errors"),
        ("archivos distintos escritos", len(files), "inventory"),
        ("subagentes", len(subs), "inventory"),
        ("errores de saldo", balance_errors, "inventory"),
        ("sesiones terminadas por saldo", balance_terminal, "inventory"),
        ("dias activos", len(active_days), "inventory"),
        ("horas de sesion", round(session_hours, 1), "inventory"),
        ("SKILL.md escritos por el agente", len(skills_written), "claims"),
        ("skills distintas cargadas", len(skills_loaded), "claims"),
        ("subagentes lanzados", sum(subagents.values()), "claims"),
        ("corridas en background", bg_total, "claims"),
        ("corridas en background exitosas", bg_ok, "claims"),
        ("semana pico", peak_week[0], "claims"),
        ("sesiones en la semana pico", peak_week[1], "claims"),
    ]

    print("=" * 78)
    print("FIGURAS PUBLICADAS (claims.json)")
    print("=" * 78)
    for label, value, source in rows:
        print(f"  {str(value):>8}  {label:<32} [{source}]")
    print()
    print("modelos:")
    for model, n in models.most_common():
        print(f"  {n:>5}  {model}")
    print()
    print("ventana:", ts(window_first), "->", ts(window_last))
    print("herramientas:", dict(tools.most_common()))


def cmd_report(args):
    """Write the human-readable data files that the docs quote."""
    con = connect(args.db)
    _, roots, subs = load_sessions(con)
    by_session = load_messages(con)

    tools = collections.Counter()
    weekly = collections.defaultdict(lambda: {"sessions": 0, "tool_calls": 0, "msgs": 0})
    projects = collections.defaultdict(lambda: {"sessions": 0, "tool_calls": 0, "files": set()})
    models = collections.Counter()
    lines = []
    total_calls = 0
    failures = 0
    messages = 0
    user_msgs = 0
    files = set()

    for s in roots:
        sid = s["session_id"]
        msgs = by_session.get(sid, [])
        messages += len(msgs)
        created = s.get("created_at_ms") or 0
        extra = jload(s.get("extra_data_json") or "{}")
        models[extra.get("effectiveModel") or "?"] += 1
        ws = s.get("workspace_dir") or "(home)"
        projects[ws]["sessions"] += 1
        wk = week(created)
        weekly[wk]["sessions"] += 1
        weekly[wk]["msgs"] += len(msgs)

        n_tool = 0
        n_fail = 0
        session_files = set()
        session_ws = s.get("workspace_dir") or "(home)"
        for m in msgs:
            if m["role"] == "user":
                user_msgs += 1
            for name, status, targs in tool_calls(m):
                n_tool += 1
                total_calls += 1
                tools[name] += 1
                if status == 3:
                    n_fail += 1
                    failures += 1
                if name in ("write", "edit"):
                    path = targs.get("file_path") or targs.get("path")
                    if path:
                        session_files.add(path)
                        files.add(path)
        projects[ws]["tool_calls"] += n_tool
        projects[ws]["files"].update(session_files)
        weekly[wk]["tool_calls"] += n_tool
        lines.append(
            f"{ts(created)}\t{sid}\t{wk}\t{s.get('status') or '-'}\t{n_tool}\t{n_fail}\t"
            f"{len(session_files)}\t{session_ws}\t{(s.get('title') or '(sin titulo)').strip()}"
        )

    lines.sort()
    out_dir = args.out
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, "sesiones.txt"), "w", encoding="utf-8") as fh:
        fh.write("# fecha\tsession_id\tsemana\testado\ttool_calls\tfallidos\tarchivos\tworkspace\ttitulo\n")
        fh.write("\n".join(lines) + "\n")

    with open(os.path.join(out_dir, "estadisticas.txt"), "w", encoding="utf-8") as fh:
        fh.write("ESTADISTICAS DE LA ERA MCODE\n")
        fh.write("=" * 60 + "\n\n")
        fh.write(f"sesiones de trabajo:\t{len(roots)}\n")
        fh.write(f"sesiones de subagente:\t{len(subs)}\n")
        fh.write(f"mensajes:\t{messages}\n")
        fh.write(f"mensajes de usuario:\t{user_msgs}\n")
        fh.write(f"tool calls:\t{total_calls}\n")
        fh.write(f"tool calls con error:\t{failures}\n")
        fh.write(f"archivos distintos escritos:\t{len(files)}\n\n")
        fh.write("MODELOS\n")
        for model, n in models.most_common():
            fh.write(f"  {n}\t{model}\n")
        fh.write("\nHERRAMIENTAS\n")
        for name, n in tools.most_common():
            fh.write(f"  {n}\t{name}\n")
        fh.write("\nSEMANAS\n")
        for wk in sorted(weekly):
            v = weekly[wk]
            fh.write(f"  {wk}\t{v['sessions']} ses\t{v['tool_calls']} tc\t{v['msgs']} msgs\n")
        fh.write("\nPROYECTOS\n")
        for ws, p in sorted(projects.items(), key=lambda kv: -kv[1]["tool_calls"]):
            fh.write(f"  {p['tool_calls']}\t{p['sessions']} ses\t{len(p['files'])} arch\t{ws}\n")

    print(f"escritos {out_dir}/sesiones.txt y {out_dir}/estadisticas.txt")

    # Markdown inventory: one row per work session, with its identifier so the
    # counts can be traced without publishing the transcripts.
    md = [
        "# Inventario de sesiones — MiniMax Code",
        "",
        f"Las {len(roots)} sesiones de trabajo abiertas en la ventana, con su carga real.",
        "Las transcripciones no se publican: cada sesión se referencia por su identificador.",
        "",
        "| # | Fecha | Sesión | Estado | Tool calls | Fallidos | Archivos | Workspace | Título |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for i, row in enumerate(lines, 1):
        (
            date,
            sid,
            wk,
            status,
            n_tool,
            n_fail,
            n_files,
            ws,
            title,
        ) = row.split("\t")
        short_ws = (
            ws.replace("/home/gris96/.hermes/workspace/ACTIVE/", "~/ACTIVE/")
            .replace("/home/gris96/.local/share/", "~/local/")
            .replace("/home/gris96", "~")
        )
        md.append(
            f"| {i} | {date[:16]} | `{sid[:16]}` | {status} | {n_tool} | {n_fail} | "
            f"{n_files} | `{short_ws}` | {title.replace('|', '/')} |"
        )
    with open(os.path.join(out_dir, "..", "INVENTARIO_SESIONES.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print(f"escrito {out_dir}/../INVENTARIO_SESIONES.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("inventory", "errors", "claims", "report"))
    parser.add_argument(
        "--db",
        default=os.environ.get("MCODE_STORE", ""),
        help="path to the MiniMax Code runtime store (SQLite); also read from $MCODE_STORE",
    )
    parser.add_argument("--json", help="also write the result as JSON to this path")
    parser.add_argument(
        "--all-sessions",
        dest="all_sessions",
        action="store_true",
        help="for 'errors': include subagent sessions as well as work sessions",
    )
    parser.add_argument(
        "--out",
        default="docs/data",
        help="output directory for the 'report' command",
    )
    args = parser.parse_args()
    if not args.db:
        parser.error(
            "pass --db PATH (or set $MCODE_STORE) pointing at the MiniMax Code runtime store"
        )
    {
        "inventory": cmd_inventory,
        "errors": cmd_errors,
        "claims": cmd_claims,
        "report": cmd_report,
    }[args.command](args)


if __name__ == "__main__":
    main()

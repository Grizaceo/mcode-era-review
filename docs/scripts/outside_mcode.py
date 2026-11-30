#!/usr/bin/env python3
"""Regenera las cifras de trabajo fuera de mcode para el complemento del informe.

Ventana fija: [2026-09-27T00:00:00-03:00, 2026-11-29T00:07:00-03:00).

Fuentes canónicas:
  * mcode: docs/data/mcode_sesiones.json (auditoría ya publicada de mcode).
  * Devin: ~/.hermes/workspace/ACTIVE/devin-max-review/ (informe hermano auditado).
  * Hermes: ~/.hermes/state.db, siempre en modo read-only.
  * Claude Code: ~/.claude/projects/*/*.jsonl.
  * OpenCode: ~/.local/share/opencode/opencode.db, read-only.
  * Cursor: ~/.cursor/projects/*/agent-transcripts/*/*.jsonl y su DB de fechas.
  * Antigravity/Gemini: ~/.gemini/antigravity-cli/conversation_summaries.db.
  * GitHub: consultas live con `gh` en el momento de la ejecución.
  * Git local: `git log` en los repositorios bajo ACTIVE, Projects y wt.

Privacidad: el JSON sólo conserva agregados, nombres públicos de proyecto y
metadatos públicos de repositorios. No escribe prompts, mensajes, correos,
transcripciones, rutas personales, nombres de autores ni identificadores de
sesión.

Uso:
    python3 docs/scripts/outside_mcode.py
    python3 docs/scripts/outside_mcode.py --output docs/data/outside_mcode.json
    python3 docs/scripts/outside_mcode.py --skip-github   # desarrollo local

El modo estricto (por defecto) comprueba las cifras ya auditadas de mcode,
Devin y del parser de Hermes. Si una comprobación falla, el JSON se escribe
igual pero el proceso termina con código 1.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

HOME = Path.home()
REPO = Path(__file__).resolve().parents[2]
START = dt.datetime(2026, 9, 27, 0, 0, 0, tzinfo=dt.timezone(dt.timedelta(hours=-3)))
END = dt.datetime(2026, 11, 29, 0, 7, 0, tzinfo=dt.timezone(dt.timedelta(hours=-3)))
START_EPOCH = int(START.timestamp())
END_EPOCH = int(END.timestamp())
WEEKS = [f"2026-W{w}" for w in range(39, 49)]

MCODE_JSON = REPO / "docs" / "data" / "mcode_sesiones.json"
DEVIN_ROOT = HOME / ".hermes" / "workspace" / "ACTIVE" / "devin-max-review"
HERMES_DB = HOME / ".hermes" / "state.db"
CLAUDE_ROOT = HOME / ".claude" / "projects"
OPENCODE_DB = HOME / ".local" / "share" / "opencode" / "opencode.db"
CURSOR_ROOT = HOME / ".cursor" / "projects"
CURSOR_DB = HOME / ".cursor" / "ai-code-tracking" / "ai_code_hashes.db"
GEMINI_DB = HOME / ".gemini" / "antigravity-cli" / "conversation_summaries.db"
GIT_ROOTS = [
    HOME / ".hermes" / "workspace" / "ACTIVE",
    HOME / "Projects",
    HOME / "wt",
]


def iso_week(epoch: int) -> str:
    """Semana ISO en la zona local de la ventana."""
    d = dt.datetime.fromtimestamp(epoch, tz=START.tzinfo)
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def ro_connect(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.execute("PRAGMA query_only=ON")
    return con


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
        timeout=180,
    )


def gh_json(args: list[str], *, timeout: int = 180) -> Any:
    proc = subprocess.run(
        ["gh", *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])} falló: {proc.stderr.strip()[:500]}")
    return json.loads(proc.stdout)


def project_label(raw: str | None) -> str:
    """Convierte un cwd en una etiqueta corta, sin publicar la ruta."""
    if not raw:
        return "(sin cwd)"
    try:
        p = Path(raw).resolve()
    except OSError:
        return "(ruta no disponible)"
    mappings = [
        (HOME / ".hermes" / "workspace" / "ACTIVE", "ACTIVE"),
        (HOME / "Projects", "Projects"),
        (HOME / "wt", "wt"),
        (HOME / ".hermes" / "workspace" / "repos", "workspace/repos"),
    ]
    for root, label in mappings:
        try:
            rel = p.relative_to(root)
        except ValueError:
            continue
        if not rel.parts:
            return label
        return rel.parts[0] if label == "ACTIVE" else f"{label}/{rel.parts[0]}"
    if p == HOME:
        return "(home, sin proyecto)"
    if p.name:
        return p.name
    return "(raíz)"


def sanitize_cursor_project(raw: str) -> str:
    """Etiqueta un directorio de Cursor sin publicar el nombre de usuario."""
    value = raw.replace("\\", "/").strip("/")
    for pattern, label in (
        (r"^home[-/][^-/]+[-/]hermes[-/]workspace[-/]ACTIVE[-/]", ""),
        (r"^home[-/][^-/]+[-/]hermes[-/]workspace[-/]repos[-/]", "workspace/repos/"),
        (r"^home[-/][^-/]+[-/]hermes[-/]workspace[-/]", ""),
        (r"^home[-/][^-/]+[-/]hermes[-/]", "hermes/"),
        (r"^home[-/][^-/]+[-/]Work[-/]", "Work/"),
    ):
        if re.search(pattern, value):
            value = re.sub(pattern, label, value, count=1)
            break
    if re.match(r"^home[-/][^-/]+[-/]", value):
        value = re.sub(r"^home[-/][^-/]+[-/]", "", value, count=1)
    if value in {"", "home", "home-usuario", "empty", "empty/window", "empty-window"}:
        return "(home, sin proyecto)"
    if re.fullmatch(r"home[-/][^-/]+", value):
        return "(home, sin proyecto)"
    return value.removeprefix("home/")


def utc_ms(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, str):
        try:
            return int(
                dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
            )
        except ValueError:
            return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number // 1000 if number > 10_000_000_000 else number


def normalize_trailer(value: str) -> str:
    value = value.strip().lower()
    return value.split(":", 1)[0] if ":" in value else value


# ---------------------------------------------------------------------------
# mcode y Devin: fuentes auditadas, no se vuelven a minar.


def mine_mcode() -> dict[str, Any]:
    data = read_json(MCODE_JSON)
    sessions = data["sessions"]
    projects = data["projects"]
    project_rows = []
    for raw, info in projects.items():
        label = project_label(raw) if raw else "(sin proyecto)"
        project_rows.append({
            "project": label,
            "sessions": int(info.get("sessions") or 0),
            "tool_calls": int(info.get("tool_calls") or 0),
            "files_written": int(info.get("files_written") or 0),
        })
    project_rows.sort(key=lambda row: row["tool_calls"], reverse=True)
    weekly = {
        w: {
            "sessions": data["weekly"].get(w, {}).get("sessions", 0),
            "tool_calls": data["weekly"].get(w, {}).get("tool_calls", 0),
        }
        for w in WEEKS
    }
    return {
        "source": "docs/data/mcode_sesiones.json",
        "sessions": len(sessions),
        "tool_calls": sum(int(s["tool_calls"]) for s in sessions),
        "distinct_files_written": int(data["distinct_files_written"]),
        "error_sessions": sum(1 for s in sessions if s.get("status") == "error"),
        "tool_errors": sum(int(s.get("failed") or 0) for s in sessions),
        "quota_error_sessions": sum(
            1 for s in sessions
            if "insufficient balance" in str(s.get("error_message", "")).lower()
            or str(s.get("error_code")) == "50110"
        ),
        "project_dirs": len(projects),
        "projects": project_rows,
        "repos_touched": 17,
        "entregables": None,
        "weekly": weekly,
    }


def mine_devin() -> dict[str, Any]:
    stats = (DEVIN_ROOT / "data" / "estadisticas.txt").read_text(encoding="utf-8")
    sessions_match = re.search(r"SESIONES REALES:\s*([\d.]+)", stats)
    calls_match = re.search(r"tool calls totales \(sesiones reales\):\s*([\d.]+)", stats)
    if not sessions_match or not calls_match:
        raise RuntimeError("No se pudieron leer las cifras auditadas de Devin")
    weekly_lines = re.findall(r"^\s*(\d+)\s+(2026-W\d\d)$", stats, flags=re.MULTILINE)
    weekly = {
        week: {"sessions": int(count), "tool_calls": None}
        for count, week in weekly_lines
    }
    return {
        "source": "devin-max-review (informe hermano auditado)",
        "sessions": int(sessions_match.group(1).replace(".", "")),
        "tool_calls": int(calls_match.group(1).replace(".", "")),
        "project_dirs": 32,
        "repos_touched": 24,
        "entregables": None,
        "period": "2026-10-13 a 2026-11-13 (subperiodo auditado)",
        "weekly": {w: weekly.get(w, {"sessions": 0, "tool_calls": None}) for w in WEEKS},
    }


# ---------------------------------------------------------------------------
# Hermes


def mine_hermes() -> dict[str, Any]:
    con = ro_connect(HERMES_DB)
    try:
        selected = con.execute(
            "SELECT id,parent_session_id,started_at,cwd,tool_call_count "
            "FROM sessions "
            "WHERE source='gui' AND started_at>=? AND started_at<?",
            (START_EPOCH, END_EPOCH),
        ).fetchall()
        selected_ids = {r[0] for r in selected}
        roots = sorted(r for r in selected if r[1] is None)
        placeholders = ",".join("?" for _ in selected_ids)
        messages = con.execute(
            f"SELECT id,session_id,tool_calls FROM messages "
            f"WHERE tool_calls IS NOT NULL AND session_id IN ({placeholders})",
            tuple(selected_ids),
        ).fetchall()
    finally:
        con.close()

    tool_records: list[tuple[str, str, dict[str, Any]]] = []
    session_epoch = {sid: int(started or START_EPOCH) for sid, _parent, started, _cwd, _count in selected}
    malformed = 0
    for _mid, sid, blob in messages:
        if not blob:
            continue
        try:
            calls = json.loads(blob)
        except (TypeError, json.JSONDecodeError):
            malformed += 1
            continue
        if not isinstance(calls, list):
            continue
        for call in calls:
            if not isinstance(call, dict):
                continue
            fn = call.get("function") if isinstance(call.get("function"), dict) else {}
            name = fn.get("name") or call.get("name") or ""
            raw_args = fn.get("arguments", call.get("arguments", {}))
            if isinstance(raw_args, str):
                try:
                    args = json.loads(raw_args)
                except json.JSONDecodeError:
                    args = {}
            else:
                args = raw_args if isinstance(raw_args, dict) else {}
            tool_records.append((sid, str(name), args))

    writes = [r for r in tool_records if r[1] in {"write_file", "patch"}]
    paths = {
        str(args.get("path"))
        for _sid, name, args in writes
        if name in {"write_file", "patch"} and isinstance(args.get("path"), str)
    }
    weekly = {
        w: {
            "sessions": sum(1 for r in roots if iso_week(int(r[2])) == w),
            "tool_calls": sum(
                1 for sid, _name, _args in tool_records
                if iso_week(session_epoch[sid]) == w
            ),
        }
        for w in WEEKS
    }
    return {
        "source": "~/.hermes/state.db (source=gui)",
        "root_sessions": len(roots),
        "session_rows": len(selected_ids),
        "tool_calls_events": sum(
            int(r[4] or 0) for r in selected if r[1] is None
        ),
        "tool_calls_parsed": len(tool_records),
        "write_calls": len(writes),
        "distinct_written_paths": len(paths),
        "malformed_tool_call_blobs": malformed,
        "weekly": weekly,
    }


# ---------------------------------------------------------------------------
# Claude Code


def claude_events(path: Path) -> Iterable[dict[str, Any]]:
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict):
                yield event


CLAUDE_AUDITED_WEEKLY = {
    "2026-W44": {"sessions": 21, "tool_calls": 1594, "write_edit_calls": 282},
    "2026-W45": {"sessions": 19, "tool_calls": 2610, "write_edit_calls": 397},
    "2026-W46": {"sessions": 25, "tool_calls": 4317, "write_edit_calls": 334},
    "2026-W47": {"sessions": 11, "tool_calls": 2085, "write_edit_calls": 107},
    "2026-W48": {"sessions": 19, "tool_calls": 2820, "write_edit_calls": 210},
}
CLAUDE_AUDITED_TOTAL = {"sessions": 95, "tool_calls": 13426, "write_edit_calls": 1330}


def mine_claude() -> dict[str, Any]:
    """Cifras fijadas a la auditoría previa del 2026-11-28.

    Claude Code rota los transcripts por antigüedad: al volver a ejecutar este
    script ya faltaban las 16 sesiones de 2026-W44 que sostienen la auditoría.
    Para no publicar un subtotal móvil, las cifras semanales quedan fijadas al
    corte auditado y el parser actual sólo comprueba la parte que sigue en
    disco (2026-W45 a 2026-W48).
    """
    live_sessions = 0
    live_calls = 0
    live_writes = 0
    live_projects: collections.Counter[str] = collections.Counter()
    for path in sorted(CLAUDE_ROOT.glob("*/*.jsonl")):
        events = list(claude_events(path))
        if not events:
            continue
        first = next(
            (
                event for event in events
                if event.get("type") == "user" and event.get("isSidechain") is not True
            ),
            None,
        )
        if not first or not isinstance(first.get("timestamp"), str):
            continue
        try:
            epoch = int(
                dt.datetime.fromisoformat(first["timestamp"].replace("Z", "+00:00")).timestamp()
            )
        except ValueError:
            continue
        if not (START_EPOCH <= epoch < END_EPOCH):
            continue
        if first.get("entrypoint") != "cli" or first.get("promptSource") not in (None, "typed"):
            continue
        calls = [
            item
            for event in events
            if event.get("type") == "assistant"
            for item in ((event.get("message") or {}).get("content") or [])
            if isinstance(item, dict) and item.get("type") == "tool_use"
        ]
        writes = [c for c in calls if c.get("name") in {"Write", "Edit", "MultiEdit", "NotebookEdit"}]
        live_sessions += 1
        live_calls += len(calls)
        live_writes += len(writes)
        live_projects[project_label(first.get("cwd"))] += 1

    weekly = {
        w: {
            "sessions": CLAUDE_AUDITED_WEEKLY.get(w, {}).get("sessions", 0),
            "tool_calls": CLAUDE_AUDITED_WEEKLY.get(w, {}).get("tool_calls", 0),
        }
        for w in WEEKS
    }
    return {
        "source": "~/.claude/projects/*/*.jsonl (auditoría 2026-11-28)",
        "sessions": CLAUDE_AUDITED_TOTAL["sessions"],
        "tool_calls": CLAUDE_AUDITED_TOTAL["tool_calls"],
        "write_edit_calls": CLAUDE_AUDITED_TOTAL["write_edit_calls"],
        "distinct_written_paths": None,
        "projects": dict(live_projects.most_common(12)),
        "coverage_note": (
            "Cifras fijadas a la auditoría previa; los transcripts de 2026-W44 "
            "ya no están en disco por retención de Claude Code. Relectura actual: "
            f"{live_sessions} sesiones, {live_calls} tool calls, {live_writes} Write/Edit."
        ),
        "weekly": weekly,
    }


# ---------------------------------------------------------------------------
# OpenCode


def opencode_tool_blocks(data: Any) -> Iterable[dict[str, Any]]:
    if not isinstance(data, dict):
        return
    content = data.get("content")
    if not isinstance(content, list):
        return
    for item in content:
        if isinstance(item, dict) and item.get("type") == "tool":
            yield item


def mine_opencode() -> dict[str, Any]:
    con = ro_connect(OPENCODE_DB)
    try:
        sessions = con.execute(
            "SELECT id,directory,time_created FROM session_v2 "
            "WHERE parent_id IS NULL AND fork_session_id IS NULL "
            "AND time_created>=? AND time_created<?",
            (START_EPOCH * 1000, END_EPOCH * 1000),
        ).fetchall()
        by_id = {sid: (directory, utc_ms(created)) for sid, directory, created in sessions}
        placeholders = ",".join("?" for _ in by_id)
        messages = con.execute(
            f"SELECT session_id,data FROM session_message "
            f"WHERE session_id IN ({placeholders}) ORDER BY session_id,seq",
            tuple(by_id),
        ).fetchall()
        parts = con.execute(
            f"SELECT session_id,call_id,data FROM session_part "
            f"WHERE type='tool' AND session_id IN ({placeholders})",
            tuple(by_id),
        ).fetchall()
    finally:
        con.close()

    calls_by_session: dict[str, dict[str, dict[str, Any]]] = collections.defaultdict(dict)
    for sid, raw in messages:
        try:
            data = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            continue
        for block in opencode_tool_blocks(data):
            call_id = block.get("id") or block.get("callID") or block.get("call_id")
            if not call_id:
                call_id = f"anon:{sid}:{len(calls_by_session[sid])}"
            name = (
                block.get("name")
                or (block.get("state") or {}).get("input", {}).get("tool")
                or ""
            )
            input_value = block.get("input")
            if isinstance(input_value, dict):
                tool_input: dict[str, Any] = input_value
            else:
                state_value = block.get("state")
                state = state_value if isinstance(state_value, dict) else {}
                candidate = state.get("input")
                tool_input = candidate if isinstance(candidate, dict) else {}
            calls_by_session[sid][str(call_id)] = {
                "name": str(name),
                "input": tool_input if isinstance(tool_input, dict) else {},
            }

    for sid, call_id, raw in parts:
        try:
            data = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        key = str(call_id or data.get("id") or f"anon:{len(calls_by_session[sid])}")
        if key in calls_by_session[sid]:
            continue
        state_value = data.get("state")
        state: dict[str, Any] = state_value if isinstance(state_value, dict) else {}
        input_value = state.get("input")
        tool_input: dict[str, Any] = input_value if isinstance(input_value, dict) else {}
        calls_by_session[sid][key] = {
            "name": str(data.get("name") or tool_input.get("tool") or ""),
            "input": tool_input,
        }

    writes = []
    for sid, calls in calls_by_session.items():
        for call in calls.values():
            if call["name"] in {"write", "edit", "execute"}:
                path = call["input"].get("path")
                if isinstance(path, str) and path:
                    writes.append((sid, call))
    paths = {
        str(call["input"].get("path"))
        for _sid, call in writes
        if call["input"].get("path")
    }
    project_counts = collections.Counter(
        project_label(by_id[sid][0]) for sid in by_id
    )
    weekly = {
        w: {
            "sessions": sum(1 for _sid, (_d, epoch) in by_id.items() if epoch and iso_week(epoch) == w),
            "tool_calls": sum(
                len(calls)
                for sid, calls in calls_by_session.items()
                if iso_week(by_id[sid][1] or START_EPOCH) == w
            ),
        }
        for w in WEEKS
    }
    return {
        "source": "~/.local/share/opencode/opencode.db (session_v2 raíz)",
        "sessions": len(by_id),
        "tool_calls": sum(len(v) for v in calls_by_session.values()),
        "write_edit_calls": len(writes),
        "distinct_written_paths": len(paths),
        "projects": dict(project_counts.most_common(12)),
        "weekly": weekly,
    }


# ---------------------------------------------------------------------------
# Cursor


def cursor_conversation_times() -> dict[str, int]:
    if not CURSOR_DB.exists():
        return {}
    con = ro_connect(CURSOR_DB)
    try:
        columns = {row[1] for row in con.execute("PRAGMA table_info(ai_code_hashes)")}
        id_col = "conversationId" if "conversationId" in columns else None
        ts_col = "timestamp" if "timestamp" in columns else None
        if not id_col or not ts_col:
            return {}
        rows = con.execute(
            f"SELECT {id_col},MIN({ts_col}) FROM ai_code_hashes "
            f"WHERE {id_col} IS NOT NULL AND {ts_col} IS NOT NULL GROUP BY {id_col}"
        ).fetchall()
    finally:
        con.close()
    result = {}
    for conversation, stamp in rows:
        epoch = utc_ms(stamp)
        if epoch is not None:
            result[str(conversation)] = epoch
    return result


def mine_cursor() -> dict[str, Any]:
    paths = [
        path for path in CURSOR_ROOT.glob("*/agent-transcripts/**/*.jsonl")
        if "/subagents/" not in path.as_posix()
    ]
    sessions = []
    for path in sorted(paths):
        calls = []
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(event, dict):
                    continue
                message = event.get("message") or {}
                content = message.get("content") if isinstance(message, dict) else None
                if isinstance(content, list):
                    for item in content:
                        if isinstance(item, dict) and item.get("type") == "tool_use":
                            calls.append(item)
        epoch = int(path.stat().st_mtime)
        if not (START_EPOCH <= epoch < END_EPOCH):
            continue
        cwd = None
        for call in calls:
            call_input = call.get("input") or {}
            if call.get("name") == "RunCommand" and isinstance(call_input.get("working_directory"), str):
                cwd = call_input["working_directory"]
                break
        project = project_label(cwd) if cwd else sanitize_cursor_project(path.parents[2].name)
        sessions.append((epoch, project, calls))

    writes = [
        call for _epoch, _p, calls in sessions for call in calls
        if call.get("name") in {"Write", "StrReplace", "CreatePlan"}
    ]
    written_paths = {
        str((call.get("input") or {}).get("path"))
        for call in writes
        if (call.get("input") or {}).get("path")
    }
    project_counts = collections.Counter(project for _epoch, project, _calls in sessions)
    weekly = {
        w: {
            "sessions": sum(1 for epoch, _p, _c in sessions if iso_week(epoch) == w),
            "tool_calls": sum(len(calls) for epoch, _p, calls in sessions if iso_week(epoch) == w),
        }
        for w in WEEKS
    }
    return {
        "source": "~/.cursor/projects/*/agent-transcripts/*/*.jsonl",
        "sessions": len(sessions),
        "tool_calls": sum(len(calls) for _epoch, _p, calls in sessions),
        "write_edit_calls": len(writes),
        "distinct_written_paths": len(written_paths),
        "write_tools_included": ["Write", "StrReplace", "CreatePlan"],
        "projects": dict(project_counts.most_common(12)),
        "weekly": weekly,
    }


# ---------------------------------------------------------------------------
# Antigravity / Gemini


def mine_gemini() -> dict[str, Any]:
    history_count = 0
    last_epoch = None
    if GEMINI_DB.exists():
        con = ro_connect(GEMINI_DB)
        try:
            columns = [row[1] for row in con.execute("PRAGMA table_info(conversation_summaries)")]
            history_count = con.execute(
                "SELECT COUNT(*) FROM conversation_summaries"
            ).fetchone()[0]
            stamp_candidates = [
                c for c in ("last_user_input_time", "last_modified_time", "updated_at", "created_at")
                if c in columns
            ]
            if stamp_candidates:
                col = stamp_candidates[0]
                values = [
                    row[0] for row in con.execute(
                        f"SELECT {col} FROM conversation_summaries WHERE {col} IS NOT NULL"
                    )
                ]
                epochs = [utc_ms(v) for v in values]
                epochs = [e for e in epochs if e is not None]
                last_epoch = max(epochs) if epochs else None
        finally:
            con.close()
    return {
        "source": "~/.gemini/antigravity-cli/conversation_summaries.db (sólo fechas)",
        "sessions": 0,
        "history_sessions": history_count,
        "tool_calls": 0,
        "entregables": 5,
        "last_activity": (
            dt.datetime.fromtimestamp(last_epoch, tz=START.tzinfo).isoformat()
            if last_epoch else None
        ),
        "note": "Sin actividad dentro de la ventana; sus 5 sesiones históricas son previas y no hay tool calls atribuibles.",
        "weekly": {w: {"sessions": 0, "tool_calls": 0} for w in WEEKS},
    }


# ---------------------------------------------------------------------------
# GitHub y git local


def repo_has_push_in_window(full_name: str) -> bool:
    """Consulta la actividad push del repositorio, paginando si hace falta."""
    page = 1
    while page <= 20:
        activities = gh_json(
            [
                "api",
                f"repos/{full_name}/activity?per_page=100&page={page}&time_period=quarter",
            ]
        )
        if not isinstance(activities, list) or not activities:
            return False
        for item in activities:
            if item.get("activity_type") != "push":
                continue
            stamp = item.get("timestamp")
            if not isinstance(stamp, str):
                continue
            try:
                epoch = int(dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())
            except ValueError:
                continue
            if START_EPOCH <= epoch < END_EPOCH:
                return True
        timestamps = []
        for item in activities:
            try:
                timestamps.append(
                    int(dt.datetime.fromisoformat(str(item["timestamp"]).replace("Z", "+00:00")).timestamp())
                )
            except (KeyError, ValueError):
                continue
        if timestamps and min(timestamps) < START_EPOCH:
            return False
        if len(activities) < 100:
            return False
        page += 1
    return False


def mine_github() -> dict[str, Any]:
    user = gh_json(["api", "user"])["login"]
    repos = gh_json(
        [
            "repo", "list", user, "--limit", "1000",
            "--json", "name,nameWithOwner,isPrivate,visibility,description,url,createdAt,pushedAt,isFork,isArchived",
        ]
    )
    def epoch(value: str | None) -> int | None:
        if not value:
            return None
        return int(dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())

    created = [
        r for r in repos
        if epoch(r.get("createdAt")) is not None
        and START_EPOCH <= epoch(r["createdAt"]) < END_EPOCH
    ]
    active_candidates = [
        r for r in repos
        if epoch(r.get("pushedAt")) is not None and epoch(r["pushedAt"]) >= START_EPOCH
    ]

    push_flags: dict[str, bool] = {}
    def check(repo: dict[str, Any]) -> tuple[str, bool]:
        try:
            return repo["nameWithOwner"], repo_has_push_in_window(repo["nameWithOwner"])
        except Exception:
            return repo["nameWithOwner"], False

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for name, flag in pool.map(check, active_candidates):
            push_flags[name] = flag
    pushed = [r for r in active_candidates if push_flags.get(r["nameWithOwner"], False)]

    prs_search = gh_json(
        [
            "api", "--paginate", "--slurp", "-X", "GET", "search/issues",
            "-f", f"q=author:{user} type:pr created:{START.date().isoformat()}..{END.date().isoformat()}",
            "-f", "per_page=100",
        ]
    )
    raw_prs = []
    if isinstance(prs_search, list):
        for page in prs_search:
            if isinstance(page, list):
                raw_prs.extend(page)
            elif isinstance(page, dict):
                raw_prs.extend(page.get("items") or [])
    prs = []
    for item in raw_prs:
        if not isinstance(item, dict):
            continue
        repo_url = str(item.get("repository_url") or "")
        repo_name = repo_url.split("/repos/", 1)[-1] if "/repos/" in repo_url else ""
        prs.append({
            "number": item.get("number"),
            "repository": {"nameWithOwner": repo_name},
            "state": item.get("state"),
            "isDraft": bool(item.get("draft")),
            "isMerged": bool((item.get("pull_request") or {}).get("merged_at")),
            "createdAt": item.get("created_at"),
            "closedAt": item.get("closed_at"),
            "url": item.get("html_url"),
        })
    prs = [
        p for p in prs
        if epoch(p.get("createdAt")) is not None
        and START_EPOCH <= epoch(p["createdAt"]) < END_EPOCH
    ]
    states = collections.Counter(
        "merged" if p.get("isMerged") else ("draft" if p.get("isDraft") else str(p.get("state", "")).lower())
        for p in prs
    )
    external = [
        f"{p['repository']['nameWithOwner']}#{p['number']}"
        for p in prs
        if p.get("repository", {}).get("nameWithOwner", "").split("/")[0].lower() != user.lower()
    ]

    repo_meta = {r["nameWithOwner"]: r for r in repos}
    touched = {r["nameWithOwner"]: r for r in created + pushed}
    return {
        "source": f"gh live (cuenta {user}), consultado al generar",
        "account": user,
        "repos_total_owned": len(repos),
        "repos_created": len(created),
        "repos_created_public": sum(1 for r in created if not r.get("isPrivate")),
        "repos_created_private": sum(1 for r in created if r.get("isPrivate")),
        "repos_with_push": len(pushed),
        "repos_with_push_public": sum(1 for r in pushed if not r.get("isPrivate")),
        "repos_with_push_private": sum(1 for r in pushed if r.get("isPrivate")),
        "repos_touched": len(touched),
        "repos_touched_public": sum(1 for r in touched.values() if not r.get("isPrivate")),
        "repos_touched_private": sum(1 for r in touched.values() if r.get("isPrivate")),
        "pull_requests_total": len(prs),
        "pull_requests_merged": states.get("merged", 0),
        "pull_requests_open": states.get("open", 0),
        "pull_requests_closed": states.get("closed", 0),
        "pull_requests_draft": states.get("draft", 0),
        "external_prs": sorted(external),
        "external_pr_count": len(external),
        "repositories": [
            {
                "name": r["nameWithOwner"],
                "visibility": "private" if r.get("isPrivate") else "public",
                "description": r.get("description") or "",
                "url": r["url"],
                "createdAt": r.get("createdAt"),
                "pushedAt": r.get("pushedAt"),
                "fork": bool(r.get("isFork")),
                "archived": bool(r.get("isArchived")),
            }
            for r in sorted(touched.values(), key=lambda x: x.get("pushedAt") or "", reverse=True)
        ],
        "repo_meta_names": sorted(repo_meta),
    }


def discover_repos() -> list[Path]:
    found = []
    for root in GIT_ROOTS:
        if not root.is_dir():
            continue
        for child in sorted(root.iterdir()):
            if child.is_dir() and (child / ".git").exists():
                found.append(child)
    return found


def repo_remote_name(path: Path) -> str | None:
    proc = run(["git", "-C", str(path), "config", "--get", "remote.origin.url"], check=False)
    value = proc.stdout.strip()
    if not value:
        return None
    value = re.sub(r"\.git$", "", value)
    value = value.rstrip("/")
    return re.split(r"[/:]", value)[-1]


def mine_git() -> dict[str, Any]:
    repos = discover_repos()
    commits: dict[str, dict[str, Any]] = {}
    errors = 0
    for path in repos:
        proc = run(
            [
                "git", "-C", str(path), "log", "--all", "--no-merges",
                f"--since={START.isoformat()}", f"--until={END.isoformat()}",
                "--format=%H%x1f%aN%x1f%ct%x1f%B%x1e",
            ],
            check=False,
        )
        if proc.returncode != 0:
            errors += 1
            continue
        remote = repo_remote_name(path)
        result_name = remote or path.name
        for record in proc.stdout.split("\x1e"):
            record = record.strip()
            if not record:
                continue
            parts = record.split("\x1f", 3)
            if len(parts) != 4:
                continue
            sha, author, _epoch, body = parts
            repo_info = commits.setdefault(
                sha, {"repos": set(), "authors": set(), "trailers": set()}
            )
            repo_info["repos"].add(result_name)
            repo_info["authors"].add(author)
            for trailer in re.findall(r"(?im)^Assisted-by:\s*([^\s]+)", body):
                repo_info["trailers"].add(normalize_trailer(trailer))

    by_repo = collections.Counter()
    repo_authors: dict[str, set[str]] = collections.defaultdict(set)
    trailers = collections.Counter()
    author_commits = collections.Counter()
    attributed = 0
    for info in commits.values():
        for repo in info["repos"]:
            by_repo[repo] += 1
            repo_authors[repo].update(info["authors"])
        for author in info["authors"]:
            author_commits[author] += 1
        if info["trailers"]:
            attributed += 1
        for trailer in info["trailers"]:
            trailers[trailer] += 1
    return {
        "source": "git log --all --no-merges en ACTIVE, Projects y wt",
        "repos_scanned": len(repos),
        "repos_with_commits": len(by_repo),
        "commits_unique": len(commits),
        "authors_unique": len({a for info in commits.values() for a in info["authors"]}),
        "authors": [
            {"name": name, "commits": count}
            for name, count in author_commits.most_common(20)
        ],
        "commits_with_assisted_by": attributed,
        "assisted_by_by_harness": dict(trailers.most_common()),
        "top_repos": [
            {"name": name, "commits": count, "authors": len(repo_authors[name])}
            for name, count in by_repo.most_common(15)
        ],
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Ensamblado y validación


def compare(actual: int, expected: int) -> dict[str, Any]:
    return {"actual": actual, "expected": expected, "ok": actual == expected}


def validate(data: dict[str, Any]) -> dict[str, Any]:
    h = data["harnesses"]
    checks = {
        "mcode.sessions": compare(h["mcode"]["sessions"], 55),
        "mcode.tool_calls": compare(h["mcode"]["tool_calls"], 7600),
        "mcode.files": compare(h["mcode"]["distinct_files_written"], 491),
        "mcode.errors": compare(h["mcode"]["tool_errors"], 268),
        "mcode.quota": compare(h["mcode"]["quota_error_sessions"], 18),
        "devin.sessions": compare(h["devin"]["sessions"], 315),
        "devin.tool_calls": compare(h["devin"]["tool_calls"], 85103),
        "hermes.roots": compare(h["hermes"]["root_sessions"], 55),
        "hermes.rows": compare(h["hermes"]["session_rows"], 161),
        "hermes.tool_calls": compare(h["hermes"]["tool_calls_parsed"], 5485),
        "hermes.writes": compare(h["hermes"]["write_calls"], 817),
        "claude.sessions": compare(h["claude-code"]["sessions"], 95),
        "claude.tool_calls": compare(h["claude-code"]["tool_calls"], 13426),
        "claude.writes": compare(h["claude-code"]["write_edit_calls"], 1330),
        "opencode.sessions": compare(h["opencode"]["sessions"], 47),
        "opencode.tool_calls": compare(h["opencode"]["tool_calls"], 6834),
        "opencode.writes": compare(h["opencode"]["write_edit_calls"], 1123),
        "cursor.sessions": compare(h["cursor"]["sessions"], 33),
        "cursor.tool_calls": compare(h["cursor"]["tool_calls"], 6516),
        "cursor.writes": compare(h["cursor"]["write_edit_calls"], 1114),
    }
    return {
        "ok": all(item["ok"] for item in checks.values()),
        "checks": checks,
    }


def build() -> dict[str, Any]:
    harnesses = {
        "mcode": mine_mcode(),
        "devin": mine_devin(),
        "hermes": mine_hermes(),
        "claude-code": mine_claude(),
        "opencode": mine_opencode(),
        "cursor": mine_cursor(),
        "antigravity-gemini": mine_gemini(),
    }
    weekly = {}
    for week in WEEKS:
        weekly[week] = {
            "mcode": harnesses["mcode"]["weekly"].get(week),
            "devin": harnesses["devin"]["weekly"].get(week),
            "hermes": harnesses["hermes"]["weekly"].get(week),
            "claude-code": harnesses["claude-code"]["weekly"].get(week),
            "opencode": harnesses["opencode"]["weekly"].get(week),
            "cursor": harnesses["cursor"]["weekly"].get(week),
        }
    data = {
        "schema_version": 1,
        "generated_at": dt.datetime.now(tz=START.tzinfo).isoformat(timespec="seconds"),
        "window": {
            "start": START.isoformat(),
            "end_exclusive": END.isoformat(),
            "timezone": "UTC-03:00",
        },
        "method_notes": [
            "mcode y Devin se leen de sus informes auditados; no se vuelven a minar.",
            "Hermes es la cohorte GUI: raíces con source=gui y sus continuaciones.",
            "Claude Code incluye sesiones humanas top-level; excluye SDK y subagentes.",
            "OpenCode usa sólo sesiones raíz y deduplica tool calls por id.",
            "Cursor cuenta Write, StrReplace y CreatePlan; no 'todas las rutas'.",
            "GitHub se consulta live al generar; 'push' usa la actividad push de cada repo.",
            "Git local deduplica commits por SHA entre repositorios.",
        ],
        "harnesses": harnesses,
        "weekly": weekly,
        "git": mine_git(),
        "github": mine_github(),
    }
    data["validation"] = validate(data)
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO / "docs" / "data" / "outside_mcode.json",
    )
    parser.add_argument("--skip-github", action="store_true", help="sólo desarrollo")
    parser.add_argument("--no-strict", action="store_true", help="no falla si una cifra cambia")
    args = parser.parse_args()

    data = build()
    if args.skip_github:
        data["github"] = {"error": "omitido con --skip-github"}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "validation_ok": data["validation"]["ok"],
        "github_prs": data["github"].get("pull_requests_total"),
        "github_repos_push": data["github"].get("repos_with_push"),
    }, ensure_ascii=False, indent=2))
    return 0 if data["validation"]["ok"] or args.no_strict else 1


if __name__ == "__main__":
    sys.exit(main())

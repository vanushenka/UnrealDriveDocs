"""Runs storyboards one after another inside the editor and quits it.

Started by capture.py as UnrealEditor.exe <project> -ExecCmds="py <this file>" (-ExecutePythonScript would close the
editor as soon as this script returns, before the tick plays a storyboard), with the environment
  DOCS_CAPTURE_BOARDS   storyboard scripts, ';' between them
  DOCS_CAPTURE_RUN_OUT  output root; each board writes to <root>/<board file name without .py>
  DOCS_CAPTURE_WARMUP   seconds to let the editor settle before the first board (default 25)
  DOCS_CAPTURE_TIMEOUT  seconds one board may take (default 600)
Writes <root>/_results.json after every board, and <root>/_done when the editor is about to quit.
"""
import json
import os
import runpy
import sys
import time
import traceback

import unreal

BOARDS = [b for b in os.environ.get("DOCS_CAPTURE_BOARDS", "").split(";") if b.strip()]
ROOT = os.environ["DOCS_CAPTURE_RUN_OUT"]
WARMUP = float(os.environ.get("DOCS_CAPTURE_WARMUP", "25"))
TIMEOUT = float(os.environ.get("DOCS_CAPTURE_TIMEOUT", "600"))

state = {"index": -1, "runner": None, "started": 0.0, "t0": time.time(), "results": [], "handle": None}


def write_results():
    os.makedirs(ROOT, exist_ok=True)
    with open(os.path.join(ROOT, "_results.json"), "w", encoding="utf-8") as handle:
        json.dump(state["results"], handle, indent=1)


def start_next():
    state["index"] += 1
    if state["index"] >= len(BOARDS):
        return False
    board = BOARDS[state["index"]]
    name = os.path.splitext(os.path.basename(board))[0]
    os.environ["DOCS_CAPTURE_OUT"] = os.path.join(ROOT, name)
    os.makedirs(os.environ["DOCS_CAPTURE_OUT"], exist_ok=True)
    state["started"] = time.time()
    state["runner"] = None
    unreal.log(f"[run_boards] starting {board}")
    try:
        runpy.run_path(board, run_name="__main__")
        state["runner"] = sys.modules["docs_capture.runner"]._active
    except Exception:
        state["results"].append({"board": board, "ok": False, "error": traceback.format_exc()})
        write_results()
    return True


def finish_current(error):
    board = BOARDS[state["index"]]
    state["results"].append({"board": board, "ok": error is None, "error": None if error is None else str(error),
                             "seconds": round(time.time() - state["started"], 1)})
    write_results()
    state["runner"] = None


def tick(_delta):
    try:
        if state["index"] < 0:
            if time.time() - state["t0"] < WARMUP:
                return
            if not start_next():
                return quit_editor()
            return
        runner = state["runner"]
        if runner is not None:
            if runner.finished:
                finish_current(runner.error)
            elif time.time() - state["started"] > TIMEOUT:
                finish_current(f"timeout after {TIMEOUT:.0f} s")
                try:
                    runner.ed.end()
                except Exception:
                    pass
            else:
                return
        if not start_next():
            quit_editor()
    except Exception:
        unreal.log_error("[run_boards] " + traceback.format_exc())
        quit_editor()


def quit_editor():
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    write_results()
    with open(os.path.join(ROOT, "_done"), "w", encoding="utf-8") as handle:
        handle.write(time.strftime("%Y-%m-%d %H:%M:%S"))
    unreal.log("[run_boards] all boards ran; quitting the editor")
    unreal.SystemLibrary.quit_editor()


state["handle"] = unreal.register_slate_post_tick_callback(tick)

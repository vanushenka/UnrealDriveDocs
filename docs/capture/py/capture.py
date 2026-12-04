"""Runs storyboards in a host project's editor and turns what they deliver into the docs' pictures.

    python capture.py run --out <folder> [--timeout 900] <board.py> [<board.py> ...]
    python capture.py encode --out <folder> [--publish <docs/source>] [--only <board or picture> ...]

`run` starts the editor of the host project with run_boards.py, which plays the boards one after another and quits;
each board writes into <folder>/<board name>/. The editor and the project come from --editor / --project or the
environment variables DOCS_CAPTURE_EDITOR (UnrealEditor.exe) and DOCS_CAPTURE_PROJECT (the .uproject). The exit code
is 0 when every board ran green.

`encode` reads each board's _deliver.json (written by a green storyboard) and makes its pictures by the standard of
IMAGES.md with encode.py: a video at 1280 px, 30 fps, a still first and last second, a PNG poster of its last frame; a
still at most 1280 px wide (a narrower crop keeps its pixels). They go to <folder>/_publish/<file>, or under --publish (docs/source) when it is given. It needs
Pillow and imageio-ffmpeg (requirements.txt) and no editor: run it outside any machine lock the run needed.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_BOARDS = os.path.join(HERE, "run_boards.py")
ENCODE = os.path.join(HERE, "encode.py")

# The standard of IMAGES.md, "Action videos" and the files' sizes.
VIDEO_WIDTH = 1280
VIDEO_FPS = 30
STILL_SECONDS = 1           # The first and the last second stand still.
MAX_VIDEO_SECONDS = 8
# encode.py's exit code for a picture over its size limit (the limits are encode.py's): nothing of it was written.
OVERSIZE_EXIT = 3
DIALOG_CROP = "dialog"
# Seconds an editor's process may take to let go of the host's binaries after it exits.
HELPER_RELEASE_SECONDS = 60


def wait_helper_released(project):
    """Waits until no process has the host's DocsCapture binary loaded (a loaded DLL cannot be opened for writing), so
    a build that follows this run can link it. True when released, or when the host has no such binary."""
    dll = os.path.join(os.path.dirname(os.path.abspath(project)), "Plugins", "DocsCapture", "Binaries", "Win64",
                       "UnrealEditor-DocsCapture.dll")
    if not os.path.isfile(dll):
        return True
    deadline = time.time() + HELPER_RELEASE_SECONDS
    while True:
        try:
            with open(dll, "r+b"):
                return True
        except PermissionError:
            if time.time() > deadline:
                return False
            time.sleep(1)


def run(args):
    editor = args.editor or os.environ.get("DOCS_CAPTURE_EDITOR")
    project = args.project or os.environ.get("DOCS_CAPTURE_PROJECT")
    if not editor or not project:
        sys.exit("give --editor and --project, or set DOCS_CAPTURE_EDITOR and DOCS_CAPTURE_PROJECT")
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    for stale in ("_done", "_results.json"):
        path = os.path.join(out, stale)
        if os.path.exists(path):
            os.replace(path, path + ".prev")
    env = dict(os.environ)
    env["DOCS_CAPTURE_BOARDS"] = ";".join(os.path.abspath(b).replace(os.sep, "/") for b in args.boards)
    env["DOCS_CAPTURE_RUN_OUT"] = out.replace(os.sep, "/")
    env["DOCS_CAPTURE_WARMUP"] = str(args.warmup)
    # The editor keeps its window layouts (the main window's and every asset editor's) and its editor settings per
    # user, not per project: EditorLayout.ini and EditorSettings.ini under
    # %LOCALAPPDATA%/UnrealEngine/<major.minor>/Saved/Config/WindowsEditor, and the layouts once more in
    # %LOCALAPPDATA%/UnrealEngine/Editor/<the layout ini's name>.json, which it reads first. -<Name>INI= gives each ini
    # a file of the host's own, named for the host, so the layouts' JSON is the host's own too; the record of opened
    # projects goes to the host as well. A host without its files yet starts from the user's, as they are.
    host = os.path.dirname(os.path.abspath(project))
    state = os.path.join(host, "Saved", "DocsCaptureEditorState")
    with open(os.path.join(os.path.dirname(editor), "..", "..", "Build", "Build.version"), encoding="utf-8") as handle:
        version = json.load(handle)
    user_state = os.path.join(os.environ["LOCALAPPDATA"], "UnrealEngine",
                              f"{version['MajorVersion']}.{version['MinorVersion']}", "Saved", "Config", "WindowsEditor")
    os.makedirs(state, exist_ok=True)
    own_state = []
    for ini in ("EditorLayout", "EditorSettings"):
        own = os.path.join(state, f"{ini}_{os.path.basename(host)}.ini")
        if not os.path.exists(own):
            shutil.copyfile(os.path.join(user_state, ini + ".ini"), own)
        own_state.append(f"-{ini}INI={own}".replace(os.sep, "/"))
    own_state.append("-ini:Engine:[ConsoleVariables]:r.Editor.ProjectEditorRecordsFile="
                     + os.path.join(state, "ProjectEditorRecords.json").replace(os.sep, "/"))
    command = [
        editor, project,
        "-ExecCmds=py " + RUN_BOARDS.replace(os.sep, "/"),
        "-nosplash",
        # Slate at scale 1.0 whatever the display's scale: the same pixels on every machine, and the window may be
        # smaller than the editor's minimum size times a display scale above 100 %.
        "-nohighdpi",
        "-abslog=" + env["DOCS_CAPTURE_RUN_OUT"] + "/editor.log",
        "-ini:EditorPerProjectUserSettings:[/Script/LiveCoding.LiveCodingSettings]:bEnabled=False",
    ] + own_state
    started = time.time()
    process = subprocess.Popen(command, env=env)
    try:
        code = process.wait(timeout=args.timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        print(f"capture: the editor was killed after {args.timeout:.0f} s")
        wait_helper_released(project)
        return 2
    print(f"capture: editor exit {code}, {time.time() - started:.0f} s")
    released = wait_helper_released(project)
    if not released:
        print(f"capture: the host's DocsCapture binary is still loaded {HELPER_RELEASE_SECONDS} s after the editor "
              f"exited: an editor process of this host is still alive")
        return 3
    if not os.path.exists(os.path.join(out, "_done")):
        print("capture: the boards did not finish (no _done marker); see editor.log")
        return 1
    with open(os.path.join(out, "_results.json"), encoding="utf-8") as handle:
        results = json.load(handle)
    for result in results:
        verdict = "green" if result["ok"] else "RED"
        print(f"  {verdict}  {os.path.basename(result['board'])}" + ("" if result["ok"] else f": {result['error']}"))
    return 0 if results and all(r["ok"] for r in results) else 1


def encode(args):
    out = os.path.abspath(args.out)
    publish = os.path.abspath(args.publish) if args.publish else os.path.join(out, "_publish")
    failures = []
    only = set(args.only or [])   # Boards and pictures named by --only; each must be found.
    for board in sorted(os.listdir(out)):
        deliver_path = os.path.join(out, board, "_deliver.json")
        if not os.path.isfile(deliver_path):
            continue
        with open(deliver_path, encoding="utf-8") as handle:
            items = json.load(handle)
        for item in items:
            if args.only:
                named = {board, item["file"]} & set(args.only)
                if not named:
                    continue
                only -= named
            target = os.path.join(publish, item["file"])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            source = os.path.join(out, board, item["source"] if "source" in item else item["sources"][0])
            crop = item["crop"]
            if crop == DIALOG_CROP:
                # A dialog is a still or a recording of its own window (still(name, Window(title)),
                # record(name, Window(title))): all of it.
                sidecar = os.path.join(source, "frames.json") if item["kind"] == "video" else source + ".json"
                with open(sidecar, encoding="utf-8") as handle:
                    if "window_title" not in json.load(handle):
                        failures.append(f"{item['file']}: crop 'dialog' needs a still or a recording of a window by "
                                        f"its title")
                        continue
                crop = "window"
            common = ["--crop", crop, "--width", str(VIDEO_WIDTH), "--limit-for", item["crop"]]
            if item["kind"] == "video":
                poster = os.path.splitext(target)[0] + ".png"
                command = [sys.executable, ENCODE, source, "--out", target, "--poster", poster, "--fps", str(VIDEO_FPS),
                           "--hold-start", str(STILL_SECONDS * VIDEO_FPS), "--hold-end", str(STILL_SECONDS * VIDEO_FPS),
                           "--max-seconds", str(MAX_VIDEO_SECONDS)] + common
                checks = [target, poster]
            else:
                # A still, or several set side by side ("sources", in order from the left).
                names = item["sources"] if "sources" in item else [item["source"]]
                stills = [os.path.join(out, board, name) + ".png" for name in names]
                command = [sys.executable, ENCODE, "--still", *stills, "--out", target] + common
                if not item.get("pointer"):
                    command.append("--no-pointer")
                if item.get("callouts") is False:
                    command.append("--no-callouts")
                checks = [target]
            done = subprocess.run(command, stdout=subprocess.DEVNULL)
            if done.returncode == OVERSIZE_EXIT:
                failures.append(f"{item['file']}: over its size limit (its size and limit above), not written")
                continue
            if done.returncode != 0:
                failures.append(f"{item['file']}: encode.py exit {done.returncode}")
                continue
            for path in checks:
                print(f"  {os.path.relpath(path, publish)}  {os.path.getsize(path) // 1000} KB")
    for name in sorted(only):
        failures.append(f"--only {name}: no board or picture of this run has that name")
    for failure in failures:
        print("FAILED " + failure)
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="play storyboards in the host's editor")
    run_parser.add_argument("--out", required=True)
    run_parser.add_argument("--editor")
    run_parser.add_argument("--project")
    run_parser.add_argument("--timeout", type=float, default=900.0)
    run_parser.add_argument("--warmup", type=float, default=25.0)
    run_parser.add_argument("boards", nargs="+")
    encode_parser = sub.add_parser("encode", help="encode what the boards of a run deliver")
    encode_parser.add_argument("--out", required=True)
    encode_parser.add_argument("--publish", help="docs/source: write the pictures at their final paths")
    encode_parser.add_argument("--only", nargs="+", metavar="NAME",
                               help="encode only these boards (folder names) or pictures (their file, as delivered)")
    args = parser.parse_args()
    return run(args) if args.command == "run" else encode(args)


if __name__ == "__main__":
    sys.exit(main())

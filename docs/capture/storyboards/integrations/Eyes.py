"""The pictures of integrations/Eyes: three views of the crossing drawn by MetaRoad's eyes.

Not an editor board: the eyes draw an MR Network document without the editor, so this script runs with any Python 3
(no lock, no editor) and runs the eyes with the engine's own Python, as the editor's door does:

    python Eyes.py --out <out> [--publish <docs>/source]

It reads the engine from DOCS_CAPTURE_EDITOR (<engine>/Engine/Binaries/Win64/UnrealEditor.exe) and the capture host from
DOCS_CAPTURE_PROJECT (<host>/<Host>.uproject): the eyes are the host's MetaRoad plugin (Content/Python/metaroad_eyes),
their libraries the host's Saved/MetaRoad/Eyes/Python/site-packages (installed there by `meta.road.Eyes.py install`;
this script never installs). The views are the plugin's shipped styles (Docs/mrs/examples/shipped) over the docs' model
document model/crossing.mrn, the scene the page names. Each picture is written to <out>/_publish/<file> to be looked at;
--publish copies them to their final paths under docs/source.

The fourth picture of the page, the contours view over map tiles, needs a map service and is not taken here.
"""

import argparse
import os
import shutil
import subprocess
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
DOCUMENT = os.path.join(CAPTURE_ROOT, "model", "crossing.mrn")

# The junction's own frame for the movements: the turns fill the picture (the crossing's arms are 40 m; its junction
# lies within 16 m of the origin). Metres east, north, radius; metres a pixel.
JUNCTION_AROUND = ("0", "0", "16")
JUNCTION_SCALE = "0.04"

# (style, frame switches, the file under docs/source). The base and graph views take the whole network: the graph's
# red lane ends are the arms' free ends.
VIEWS = [
    ("base", [], "img/integrations/eyes-base.png"),
    ("graph", [], "img/integrations/eyes-graph.png"),
    ("movements", ["--around", *JUNCTION_AROUND, "--scale", JUNCTION_SCALE], "img/integrations/eyes-movements.png"),
]


def _required(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"set {name} (see the capture manual, section 1)")
    return value


def _paths():
    editor = _required("DOCS_CAPTURE_EDITOR")
    project = _required("DOCS_CAPTURE_PROJECT")
    engine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(editor)))))
    python = os.path.join(engine, "Engine", "Binaries", "ThirdParty", "Python3", "Win64", "python.exe")
    host = os.path.dirname(os.path.abspath(project))
    plugin = os.path.join(host, "Plugins", "MetaRoad")
    site = os.path.join(host, "Saved", "MetaRoad", "Eyes", "Python", "site-packages")
    for path in (python, plugin, site, DOCUMENT):
        if not os.path.exists(path):
            sys.exit(f"missing: {path}")
    return python, plugin, site


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="a new folder for this run, outside the repository")
    parser.add_argument("--publish", help="docs/source: copy the pictures to their final paths")
    args = parser.parse_args()

    python, plugin, site = _paths()
    styles = os.path.join(plugin, "Docs", "mrs", "examples", "shipped")
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([os.path.join(plugin, "Content", "Python"), site])
    views_dir = os.path.join(os.path.abspath(args.out), "views")
    os.makedirs(views_dir, exist_ok=True)

    made = []
    for style, frame, file in VIEWS:
        name = "crossing-" + style
        command = [python, "-B", "-m", "metaroad_eyes", "view", "--network", DOCUMENT,
                   "--style", os.path.join(styles, style + ".mrs"), "--name", name, "--out", views_dir, *frame]
        result = subprocess.run(command, env=env, capture_output=True, text=True)
        if result.returncode != 0:
            sys.exit(f"the {style} view failed ({result.returncode}):\n{result.stdout[-2000:]}{result.stderr[-2000:]}")
        drawn = os.path.join(views_dir, f"{name}.{style}.png")
        target = os.path.join(os.path.abspath(args.out), "_publish", *file.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(drawn, target)
        made.append((file, target))
        print(f"{file}: {os.path.getsize(target) // 1024} KB")

    if args.publish:
        for file, target in made:
            final = os.path.join(os.path.abspath(args.publish), *file.split("/"))
            os.makedirs(os.path.dirname(final), exist_ok=True)
            shutil.copyfile(target, final)
            print(f"published {file}")


if __name__ == "__main__":
    main()

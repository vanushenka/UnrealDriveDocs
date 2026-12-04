"""What the build scripts of the model figures share: the MetaRoad plugin's eyes on the path, and where a draft is written.

    python <figure>.py [--plugin <MetaRoad plugin folder>] [--out <file.mrn>]

Each script writes one draft MR Network document (`docs/capture/model/<figure>.mrn` by default) with the eyes' draft verbs
(`metaroad_eyes.document_verbs`, the helpers of `metaroad_eyes.tests.draft_district`). The eyes need the Python they were
installed for (the engine's, with the project's `Saved/MetaRoad/Eyes/Python/site-packages`), as `docs/tools/model_figure.py`
does. A document of a built junction is not drafted here: only the editor writes one.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools')))
from model_figure import Refused, eyes_from  # noqa: E402  (the figure tool finds the eyes the same way)


def start(script):
    """The eyes on the path; the document path to write (the script's name beside the figures, or --out)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--plugin', default=os.environ.get('METAROAD_PLUGIN'), help='the MetaRoad plugin folder')
    parser.add_argument('--out', help='the document to write')
    args = parser.parse_args()
    try:
        eyes_from(args.plugin)
    except Refused as r:
        sys.exit('draft refused: %s' % r)
    name = os.path.splitext(os.path.basename(script))[0]
    return args.out or os.path.normpath(os.path.join(HERE, '..', name + '.mrn'))


def write(doc, out):
    doc.write(out)
    print('wrote', out)

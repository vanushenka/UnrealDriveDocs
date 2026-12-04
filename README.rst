MetaRoad documentation
======================

The user documentation of MetaRoad, a plugin for Unreal Engine that builds road networks, junctions and HD maps.
It is a Sphinx site written in MyST Markdown and published on Read the Docs. The pages are under ``docs/source/``.

Build the site locally, from the repository's top::

    python -m pip install -r docs/requirements.txt
    python -m sphinx -b html docs/source <output folder>

Writing a page or taking a picture: start with ``AGENTS.md``.

# Configuration file for the Sphinx documentation builder.

# -- Project information

project = 'MetaRoad'
copyright = '2026, Ivan Zhukov'
author = 'Ivan Zhukov'

release = '4.0'
version = '4.0.0'

# -- General configuration

extensions = [
    'myst_parser',
    'sphinxcontrib.mermaid',
    'sphinx_design',
    'sphinx_copybutton',
    'sphinx_reredirects',
    'sphinxcontrib.video',
]

# Not part of the site: the Fab store page text.
exclude_patterns = ['FAB_STORE_PAGE.md']

# Consistent, doc-friendly look for all Mermaid diagrams (grayscale, renders client-side).
mermaid_light_theme = 'neutral'
# securityLevel 'loose' lets node labels use inline HTML (bigger/bolder title + smaller/dimmer subtitle).
# Keep startOnLoad False: the extension runs mermaid itself.
mermaid_init_config = {"startOnLoad": False, "securityLevel": "loose"}

# Auto-generate slug anchors for headings (h1..h4) so in-page cross-links like
# `[text](/section/Page.md#some-heading)` resolve. Without this, MyST does not emit
# implicit heading targets and every #anchor cross-reference warns.
myst_heading_anchors = 4

# ::: fences, definition lists, and {{name}} substitutions (the Pro / Experimental badges).
myst_enable_extensions = ['colon_fence', 'deflist', 'attrs_inline', 'substitution']
myst_substitutions = {
    'pro': '{bdg-warning}`Pro`',
    'experimental': '{bdg-secondary}`Experimental`',
}

# Old page paths that moved or were replaced.
redirects = {
    'create-tools/IntersectionTool': 'JunctionTool.html',
    'getting-started/QuickStartTJunctionManual': 'QuickStartConnect.html',
    'getting-started/QuickStartTJunctionAuto': 'QuickStartJunction.html',
    'reference/CPP_API': '../runtime/NetworkBlueprint.html',
}

# -- Options for HTML output

html_theme = 'furo'

html_theme_options = {
    'light_css_variables': {
        'color-brand-primary': '#1b6ca8',
        'color-brand-content': '#1b6ca8',
        # The logo is drawn for a dark ground: the sidebar stays dark in light mode too.
        'color-sidebar-background': '#343131',
        'color-sidebar-brand-text': '#f0f0f0',
        'color-sidebar-caption-text': '#9fb3c4',
        'color-sidebar-link-text': '#d8d8d8',
        'color-sidebar-link-text--top-level': '#ececec',
        'color-sidebar-item-background--hover': '#444141',
        'color-sidebar-search-background': '#2a2828',
        'color-sidebar-search-text': '#f0f0f0',
        'color-sidebar-search-border': '#555',
        'color-sidebar-search-icon': '#bbb',
        'color-sidebar-background-border': '#3d3a3a',
    },
    'dark_css_variables': {
        'color-brand-primary': '#6cb4ee',
        'color-brand-content': '#6cb4ee',
        'color-sidebar-background': '#242222',
    },
    'sidebar_hide_name': True,
}

# These folders are copied to the documentation's HTML output
html_static_path = ['_static']

html_logo = "_static/metaroad-wordmark-on-dark.svg"

html_favicon = "_static/favicon.ico"

html_css_files = [
    'css/docs.css',
]

# -- Options for EPUB output
epub_show_urls = 'footnote'

"""Build the single-page documentation without executing any notebooks."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "_extensions"))

project = "Nonlinear anisotropic material plugin"
author = "Mohammad Reza Farhadinia"
copyright = "2026, Mohammad Reza Farhadinia"
root_doc = "intro"
language = "en"

extensions = ["myst_parser", "sphinx.ext.mathjax", "sphinx_copybutton", "original_code"]
myst_enable_extensions = ["dollarmath", "colon_fence"]
myst_heading_anchors = 4
exclude_patterns = ["_build", "_extra", "_extensions", "_templates"]
templates_path = ["_templates"]
html_static_path = ["_static"]
html_extra_path = ["_extra"]
html_baseurl = "https://farhadinia.github.io/Nonlinear-Anisotropic-Material-Plugin/"
html_theme = "furo"
html_title = "Nonlinear material plugin"
html_show_sourcelink = False
html_copy_source = False
html_show_sphinx = False
html_css_files = ["docs.css"]
html_js_files = ["navigation.js"]
html_sidebars = {
    "**": [
        "sidebar/brand.html",
        "sidebar/scroll-start.html",
        "sidebar/navigation.html",
        "sidebar/scroll-end.html",
    ],
}
html_theme_options = {
    "sidebar_hide_name": False,
    "top_of_page_buttons": [],
    "light_css_variables": {
        "color-brand-primary": "#24547c",
        "color-brand-content": "#24547c",
        "color-foreground-primary": "#243143",
        "color-foreground-secondary": "#526071",
        "color-foreground-muted": "#626e7c",
        "color-background-primary": "#f8f8f8",
        "color-background-secondary": "#f8f8f8",
        "color-background-border": "#e1e5e9",
        "color-sidebar-background": "#f8f8f8",
        "color-sidebar-background-border": "#f8f8f8",
        "color-highlight-on-target": "transparent",
        "color-code-background": "#ffffff",
        "color-code-foreground": "#263244",
    },
    "dark_css_variables": {
        "color-brand-primary": "#9ac4e8",
        "color-brand-content": "#9ac4e8",
        "color-foreground-primary": "#ebeff4",
        "color-foreground-secondary": "#bbc6d2",
        "color-foreground-muted": "#9daab9",
        "color-background-primary": "#182029",
        "color-background-secondary": "#202a34",
        "color-background-border": "#384653",
        "color-highlight-on-target": "transparent",
        "color-code-background": "#1c2630",
        "color-code-foreground": "#ebeff4",
    },
}

pygments_style = "xcode"
pygments_dark_style = "monokai"
highlight_language = "none"
copybutton_selector = "div.literal-block-wrapper div.highlight pre"
copybutton_only_copy_prompt_lines = False
copybutton_remove_prompts = False

# Local MathJax makes the equations independent of third-party CDNs.
mathjax_path = "mathjax/tex-svg.js"
mathjax3_config = {
    "svg": {"fontCache": "local"},
    "options": {"skipHtmlTags": ["script", "noscript", "style", "textarea", "pre", "code"]},
}

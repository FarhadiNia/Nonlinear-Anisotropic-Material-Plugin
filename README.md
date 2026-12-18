# Nonlinear-Anisotropic-Material-Plugin

Documentation for the nonlinear anisotropic material plugin for Ansys Lumerical FDTD, written by Mohammad Reza Farhadinia under the supervision of Nicolas Olivier at the Laboratory for Optics and Biosciences.

**[Read the guide](https://farhadinia.github.io/Nonlinear-Anisotropic-Material-Plugin/intro.html)** · **[Research article](https://doi.org/10.1364/OE.603121)**

## Documentation development

The complete guide is in `docs/intro.md`. It uses Sphinx, MyST Markdown, and the Furo theme, with local MathJax for equations. The original published notebook and Markdown files are archived under `docs/_extra/_sources/`. The `original-code` directive reads the Python cells directly from the assignment notebook for display without executing them.

To build the static site locally, install the documentation dependencies and run Sphinx:

```sh
python -m pip install -r requirements-docs.txt
python -m sphinx -W --keep-going -b html -d _build/doctrees docs _build/html
```

The generated homepage is `_build/html/intro.html`. The GitHub Actions workflow publishes this static site on the existing `gh-pages` branch. Existing book URLs redirect to the appropriate sections of the continuous guide.

The current École Polytechnique, Institut Polytechnique de Paris and LOB logos are the official affiliation marks displayed on the [laboratory's website](https://portail.polytechnique.edu/lob/en). The [École Polytechnique media kit](https://www.polytechnique.edu/presse/kit-media) provides the corresponding institutional branding resources. Institutional marks retain their respective ownership.

"""Include a published source cell verbatim as a static Sphinx code card."""
import json
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.directives.code import container_wrapper
from sphinx.util.docutils import SphinxDirective


class OriginalCode(SphinxDirective):
    required_arguments = 1
    has_content = False
    option_spec = {"caption": directives.unchanged_required}

    def run(self):
        source_path = Path(self.env.srcdir) / "_extra" / "_sources" / "assign-value.ipynb"
        self.env.note_dependency(str(source_path))
        notebook = json.loads(source_path.read_text(encoding="utf-8"))
        cell_index = int(self.arguments[0])
        cell = notebook["cells"][cell_index]
        if cell["cell_type"] != "code":
            raise self.error(f"Notebook cell {cell_index} is not a code cell.")

        code = "".join(cell["source"])
        block = nodes.literal_block(code, code, language="python")
        # A historical syntax-test cell is intentionally invalid Python.
        block["force"] = True
        self.set_source_info(block)
        if "caption" in self.options:
            block = container_wrapper(self, block, self.options["caption"])
        block["ids"].append(f"original-code-{cell_index}")
        return [block]


def setup(app):
    app.add_directive("original-code", OriginalCode)
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}

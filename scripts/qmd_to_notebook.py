"""Builds a Jupyter notebook from a chapter written as a Quarto page, so that the page and the
notebook students download always have the same content.

    python qmd_to_notebook.py ../chapters/2.2-python-for-spatial-vector-data.qmd ../notebooks

What carries over
  - the title and the headings (sections are numbered from the number at the start of the title)
  - paragraphs, lists and inline formatting
  - ```{python} cells become code cells, with any "#|" option lines removed
  - ::: {.yourturn} blocks become a text cell followed by an empty code cell
  - ::: {.callout-...} blocks become quoted text with the callout title in bold
What is left out (page only)
  - raw HTML blocks, HTML comments, ::: {.figcap} and ::: {.nb-skip} blocks
Notebooks are saved without outputs, so students see their own results when they run the cells.
"""
import re
import sys
from pathlib import Path

import nbformat
import yaml
from nbformat import v4


def convert(qmd_path, out_dir):
    text = Path(qmd_path).read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    front, body = yaml.safe_load(m.group(1)), text[m.end():]
    title = front["title"]
    pm = re.match(r"^(\d+(?:\.\d+)*)\s", title)
    prefix = pm.group(1) if pm else None

    cells, buf = [v4.new_markdown_cell(f"# {title}\n\n*This notebook goes with the chapter of the same name in the online book.*")], []
    counters = [0, 0, 0]

    def flush():
        txt = "\n".join(buf).strip()
        buf.clear()
        if txt:
            cells.append(v4.new_markdown_cell(txt))

    lines, i = body.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("<!--"):                                   # HTML comment, page only
            while "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```"):                                    # a fenced block
            info, block = s[3:].strip(), []
            i += 1
            while not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            if info == "{python}":
                flush()
                code = [l for l in block if not l.strip().startswith("#|")]
                cells.append(v4.new_code_cell("\n".join(code).strip("\n")))
            elif info == "{=html}":
                pass
            else:
                buf.extend([f"```{info}"] + block + ["```"])
            continue
        dm = re.match(r"^:{3,}\s*\{(.*)\}\s*$", s)                 # a fenced div
        if dm:
            attrs, inner = dm.group(1), []
            i += 1
            while not re.match(r"^:{3,}\s*$", lines[i].strip()):
                inner.append(lines[i])
                i += 1
            i += 1
            if ".yourturn" in attrs:
                flush()
                prose, code, k = [], None, 0
                while k < len(inner):
                    if inner[k].strip().startswith("```"):
                        k += 1
                        blk = []
                        while not inner[k].strip().startswith("```"):
                            blk.append(inner[k])
                            k += 1
                        code = "\n".join(blk)
                    else:
                        prose.append(inner[k])
                    k += 1
                cells.append(v4.new_markdown_cell("\n".join(prose).strip()))
                cells.append(v4.new_code_cell(code or "# your code here"))
            elif ".callout" in attrs:
                tm = re.search(r'title="([^"]*)"', attrs)
                quoted = ([f"> **{tm.group(1)}**", ">"] if tm else []) + [("> " + l) if l.strip() else ">" for l in inner]
                buf.extend([""] + quoted + [""])
            continue                                               # figcap, nb-skip and others are page only
        hm = re.match(r"^(#{2,4})\s+(.*)$", line)
        if hm:
            flush()
            depth = len(hm.group(1)) - 1
            counters[depth - 1] += 1
            for j in range(depth, 3):
                counters[j] = 0
            num = ".".join([prefix] + [str(c) for c in counters[:depth]]) if prefix else ""
            buf.append(f"{hm.group(1)} {num + ' ' if num else ''}{hm.group(2)}")
            i += 1
            continue
        buf.append(line)
        i += 1
    flush()

    nb = v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    out = Path(out_dir) / (Path(qmd_path).stem + ".ipynb")
    nbformat.write(nb, out)
    n_code = sum(c.cell_type == "code" for c in cells)
    print(f"wrote {out} ({len(cells)} cells, {n_code} code)")


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])

# Notebooks

Each chapter that has code is written once, as a Quarto page in `chapters/`, and the notebook students download is built from that page. This keeps the two the same.

## How a chapter is written

- Prose is normal Quarto markdown. Headings are numbered from the number at the start of the chapter title.
- Code that students run goes in a `{python}` cell. The page shows the code with its output, and the notebook gets the code without output.
- An exercise goes in a `::: {.yourturn}` block, with the instructions as text and an empty `python` block. On the page it shows as a "Your turn" cell, and in the notebook as a text cell followed by an empty code cell.
- Callouts become quoted text in the notebook. Raw HTML blocks, HTML comments and `::: {.figcap}` blocks are left out of the notebook.
- A cell that should not run when the page is built (such as one that writes a file) starts with `#| eval: false`.

## Rebuilding the notebook

After editing a chapter, run this from the top of the repository.

```
python scripts/qmd_to_notebook.py chapters/2.2-python-for-spatial-vector-data.qmd notebooks
```

Rendering a chapter that has `{python}` cells needs the packages in `requirements.txt`. Quarto saves the results of each run in `_freeze/`, so the book can be rendered without Python until a chapter with code changes.

## Data

The notebooks read their data from the `data/` folder next to them if it exists. Otherwise they read the same files from the course repository on GitHub, so a notebook downloaded on its own will still work once the files are on the `master` branch.

# draw.io figures with LaTeX (optional)

Use only when the user asks for draw.io figures, or picks them when offered. Otherwise keep the skill's normal diagram rules.

## When a figure earns its place
- Something the reader has to picture: geometry (regions, boundaries, boxes), a network with values on its edges, a forward and backward path, a sliding window, volumes through layers.
- Not for formula lists, plain tables or a simple linear flow (Mermaid or a table does that).
- Agree the list of figures first when there are more than about three.

## Files
- `drawio/<name>.drawio` (source) and `drawio/<name>.png` next to the document. Uncompressed XML, so it stays diffable.
- Embed: `![alt text](drawio/<name>.png)`, then `*Figure ([editable source](drawio/<name>.drawio)).*`
- A figure that gives away an answer goes inside the collapsed solution; a figure of the question's setup goes outside.
- Many figures: generate them from one script, so a fix can be re-applied to all.

## LaTeX in labels
- Set `math="1"` on `<mxGraphModel>` (same as Extras > Mathematical Typesetting) and `html=1;` in each text style.
- Inline math: `\({ ... }\)`. **Keep the inner braces.** Without them the formula may break onto new lines at `=`.

```text
\({\delta_h = -0.25}\)    stays on one line
\(\delta_h = -0.25\)      may split at "="
```

- Mixed labels work: `h3 edge: \({x_1 + 2x_2 = 1}\)`.
- In XML attributes escape `&`, `<`, `>` and quotes. Inside math write `\le`, `\ge`, `\lt`, not `<` or `>`.
- LaTeX is taller than plain text (fractions, underbraces). Leave about 1.5 times the vertical spacing.

## Export and check
```
python scripts/drawio_export.py drawio
```
It switches `math="1"` on where a file contains math, warns about unbraced `\(`, and exports PNGs with the draw.io desktop CLI (set `DRAWIO` to its path if it is not found).

Then **open every PNG**. Overlapping labels, math left as raw source and clipped text only show in the image. Fix, re-export, look again.

## Check before delivering
- Every value in a figure matches the text and was verified the same way.
- Every image link resolves.
- Tell the user that editing a `.drawio` file needs a re-export, and that VS Code may show a cached image until the preview is reopened.

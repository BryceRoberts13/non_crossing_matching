## non-crossing-matching

Generate, save, and visualize **non-crossing perfect matchings** on \(\{1,\dots,2n\}\) (Catalan objects).

### Install (recommended: uv)

From this repo directory:

```bash
uv sync
```

### CLI

This package installs a CLI:

```bash
uv run non-crossing-matching --help
```

#### Generate and save (TXT + JSON)

```bash
uv run non-crossing-matching generate --n 4
```

This writes:
- `matchings_n4.txt` (one matching per line as `(a,b)(c,d)...`)
- `matchings_n4.json` (a JSON list; each matching is `[[a,b],[c,d],...]`)

To write only the first `K` matchings:

```bash
uv run non-crossing-matching generate --n 6 --limit 25 --out-prefix out/matchings_n6_first25
```

#### Visualize by index

Generate on the fly and visualize the `index`-th matching:

```bash
uv run non-crossing-matching viz --n 5 --index 7 --style circle
uv run non-crossing-matching viz --n 5 --index 7 --style arcs
```

Visualize from a saved file:

```bash
uv run non-crossing-matching viz --in-json matchings_n5.json --index 7 --style circle
uv run non-crossing-matching viz --in-txt matchings_n5.txt --index 7 --style arcs
```

Save an image instead of opening a window:

```bash
uv run non-crossing-matching viz --n 6 --index 10 --style circle --out-image images/m10.png
```

#### Visualize one matching from text

```bash
uv run non-crossing-matching viz-one --pairs "(1,4)(2,3)" --style arcs
```

#### Visualize many matchings on one big figure

Show **all** matchings for a given `n` (can get large fast):

```bash
uv run non-crossing-matching viz-many --n 5 --style circle
```

Show an explicit set of indices:

```bash
uv run non-crossing-matching viz-many --n 6 --indices 0,1,7,10 --style arcs
```

Show slice/range selections (Python-slice style):
- `a:b` means `a, a+1, ..., b-1`
- `:b` means `0..b-1`
- `a:` means `a..end`
- `a:b:s` means step `s`

```bash
uv run non-crossing-matching viz-many --n 7 --ranges 0:12,50:60,10:100:10 --style circle
```

You can combine `--indices` and `--ranges` (union).

Grid controls and export:

```bash
uv run non-crossing-matching viz-many --n 6 --ranges 0:20 --cols 5 --out-image images/n6_first20.png
```

#### Manim: visualize many matchings as a grid (PNG)

Install the optional Manim dependency:

```bash
uv sync --extra manim
```

Render a grid of matchings and write the final frame as a PNG:

```bash
uv run non-crossing-matching manim-grid --n 6 --style circle --cols 12 --out images/n6_all.png
```

### Library usage

```python
from non_crossing_matching.generate import iter_non_crossing_matchings

for m in iter_non_crossing_matchings(3):
    print(m)
```

### Notes on scale

The number of non-crossing perfect matchings on \(2n\) points is the Catalan number \(C_n\), which grows quickly. Writing `matchings_n{n}.json` for large `n` will create very large files.


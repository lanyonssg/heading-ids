# heading-ids

Gives every heading in a [Lanyon](https://github.com/lanyonssg/lanyon) site an
`id`, so that it can be linked to. To use it, add it to your site's
`_config.yml`:

```yaml
plugins:
  - https://github.com/lanyonssg/heading-ids.git
```

`<h2>Getting Started</h2>` becomes `<h2 id="getting-started">Getting
Started</h2>`, and `/guide.html#getting-started` opens the page at that
heading. Browsers don't do this without the `id`.

It covers `h1` to `h6` in every HTML and PHP page, whether they were written in
Markdown, HTML, a layout or an include.

## How the id is made

It is the heading's text through Lanyon's `kebab_case`: lowercase words, joined
by hyphens. Formatting is ignored.

| Heading | `id` |
| --- | --- |
| `What's new?` | `whats-new` |
| `Version 1.2` | `version-1-2` |
| `A - B` | `a-b` |
| `???` | `section`, as there are no words |

- A heading that already has an `id` keeps it.
- If the `id` is already used on the page, `-1` is added, then `-2` and so on.
- Headings in the page itself are numbered before those from its layout, so
  changing the layout doesn't break links to them.

## For other plugins

The ids in a page's own content are added by a `.html` file type handler, before
the layout is applied. A plugin that needs them can require this one in its
`_config.yml` and register its own `.html` handler, which then runs after it.
[table-of-contents](https://github.com/lanyonssg/table-of-contents) does this.

## Tests

With Lanyon installed (`pip install -e path/to/lanyon`):

```
python3 -m unittest discover tests
```

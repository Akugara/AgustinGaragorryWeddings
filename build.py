#!/usr/bin/env python3
"""
Static include builder for the site.

Shared blocks (nav, footer, Instagram) live once in partials/*.html.
Each page marks where a block goes with:

    <!-- @include nav -->
    ...whatever is here gets replaced by partials/nav.html...
    <!-- @endinclude nav -->

Pages under fi/ are the Finnish translations and use the same include
markers, but pull from the Finnish partial when one exists
(partials/nav.fi.html overrides "nav" for fi/ pages only; partials with
no language variant, like head-assets, are shared as-is).

Run `python3 build.py` after editing a partial (e.g. adding a new wedding to
partials/nav.html), then commit. Output stays plain static HTML for GitHub Pages.
"""
import re, glob, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PARTIALS_DIR = os.path.join(ROOT, "partials")
FI_DIR = os.path.join(ROOT, "fi")

def load_partials():
    base = {}
    fi_overrides = {}
    for path in glob.glob(os.path.join(PARTIALS_DIR, "*.html")):
        base_name = os.path.basename(path)
        content = open(path, encoding="utf-8").read().strip("\n")
        if base_name.endswith(".fi.html"):
            name = base_name[: -len(".fi.html")]
            fi_overrides[name] = content
        else:
            name = os.path.splitext(base_name)[0]
            base[name] = content

    fi = dict(base)
    fi.update(fi_overrides)
    return base, fi

def apply_partials(files, partials):
    changed = 0
    for f in files:
        s = open(f, encoding="utf-8").read()
        orig = s
        for name, html in partials.items():
            pat = re.compile(
                r"<!-- @include " + re.escape(name) + r" -->.*?<!-- @endinclude " + re.escape(name) + r" -->",
                re.S,
            )
            repl = f"<!-- @include {name} -->\n{html}\n<!-- @endinclude {name} -->"
            s = pat.sub(lambda _: repl, s)
        if s != orig:
            open(f, "w", encoding="utf-8").write(s)
            changed += 1
            print(f"  updated {os.path.relpath(f, ROOT)}")
    return changed

def main():
    base_partials, fi_partials = load_partials()
    if not base_partials:
        sys.exit("No partials found in partials/")

    changed = apply_partials(glob.glob(os.path.join(ROOT, "*.html")), base_partials)
    if os.path.isdir(FI_DIR):
        changed += apply_partials(glob.glob(os.path.join(FI_DIR, "*.html")), fi_partials)

    print(f"Done. {changed} file(s) updated, {len(base_partials)} base partial(s): "
          f"{', '.join(sorted(base_partials))}")

if __name__ == "__main__":
    main()

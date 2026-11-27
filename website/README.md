# Documentation website

Built with [Docusaurus](https://docusaurus.io/). Needs Node.js 20 or later.

```bash
npm install
npm start              # local preview at http://localhost:3000
npm run build          # static site in build/
npm run serve          # preview the build
npm run examples       # regenerate the example pages from ../examples
```

| Folder | Content |
|---|---|
| `docs/getting-started/`, `docs/api/`, `docs/release-notes.md` | edit by hand |
| `docs/examples/` | generated from the notebooks: do not edit |
| `src/pages/index.js` | home page; it shows the charts of `docs/examples/img/` |
| `src/css/custom.css` | colours, fonts and layout of the whole site |
| `scripts/` | example converter and version manager |

## Versions

The menu at the top right of the website chooses the documentation version.

| Folder | Content |
|---|---|
| `docs/` | the version being written |
| `versioned_docs/`, `versioned_sidebars/`, `versions.json` | released versions, shown on the website |
| `archive/` | old versions, kept but not shown |

`versioned_docs/`, `versioned_sidebars/` and `versions.json` are created by the
first release.

```bash
npm run versions -- list
npm run versions -- release 0.1.0
npm run versions -- archive 0.1.0
npm run versions -- restore 0.1.0
```

### Release a version

1. If the notebooks changed, run `npm run examples`.
2. In `docs/release-notes.md`, replace "in development" with the release date.
3. Set the same version in `../formulae_api/__init__.py` and `../pyproject.toml`.
4. Run `npm run versions -- release <version>`, then `npm run build`.
5. Add a section for the next version in `docs/release-notes.md`.

After the first release, the website opens on the **latest released version**.
Changes in `docs/` appear under **Next (unreleased)**, at `/docs/next/`.

### Fix a released version

Edit the page in `versioned_docs/version-<version>/`. Make the same change in
`docs/` if it also applies to the next version.

### Archive a version

When the menu holds too many versions, archive the oldest ones. Their pages are
removed from the website, so old links to them stop working. The latest version
cannot be archived.

## Publishing on GitHub Pages

`../.github/workflows/docs.yml` builds and publishes the site after each push to
`main` that changes `website/`. Pull requests are built but not published.

One setting is needed on GitHub: **Settings → Pages → Source → GitHub Actions**.

The address of the site is provided by the workflow. To try another address on
your computer:

```bash
BASE_URL=/formula-e-api npm run build && npm run serve
```

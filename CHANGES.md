# Changes

## 1.2.0 (unreleased)

- REST API for Volto and other clients: `@pins` on the site root (GET the list; POST to pin; PATCH to star, move or
  sort; DELETE `@pins/<uid>` to unpin). Needs `plone.restapi`, which every Volto site has.
- Volto add-on `@plone-collective/volto-pins` (in `frontend/`): Pin / Unpin button, Pinned pages block, and a
  personal Pinned pages page linked from the toolbar. Released to npm separately.
- The Classic Dashboard box and the REST API share one list-building function, so they always show the same pins.

## 1.1.0 (2026-12-21)

First release on PyPI.

New:

- Stars: starred pins stay at the top of the Pinned pages box.
- Order menu on the box: My order (arranged with up / down buttons), name A to Z or Z to A, or date pinned, newest
  or oldest first. Each person's choice is remembered. Sorting by date shows when each page was pinned.
- `@@pin` takes `do=star`, `unstar`, `up`, `down` and `sort`.

Changed:

- Pins are stored as records (page, pinning order, date pinned, star). Upgrade step 1000 → 1100 converts existing
  pins, keeping their order; pins made before 1.1.0 have no recorded date.
- Uninstalling now takes the Pinned pages box off every Dashboard (in any column) and forgets who got it, so
  installing again gives everyone the box at their next sign-in. Pins are kept.
- The Pinned pages box shows only in sites that have the add-on installed.
- The uninstall profile is hidden from the add-on lists.
- `@@pin` accepts only a single `uid`, `do` and `sort` value.
- The labels in the box can be translated.

Project:

- Tests (`pip install -e ".[test]"`, then `zope-testrunner --test-path src -s collective.pins`), and GitHub Actions
  workflows that run them on Plone 6.2 and publish tagged releases to PyPI.
- License (GPL-2.0-only), package metadata, README screenshots.

## 1.0.0

- First version (not published on PyPI): Pin / Unpin button, Pinned pages Dashboard portlet, box added to the
  Dashboard at first sign-in, uninstall profile.

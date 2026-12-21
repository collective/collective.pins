# Changes

## 1.1.0 (unreleased)

- Stars: starred pins stay at the top of the Pinned pages box.
- Order menu on the box: My order (arranged with up / down buttons), name A to Z or Z to A, or date pinned, newest
  or oldest first. Each person's choice is remembered. Sorting by date shows when each page was pinned.
- Pins are stored as records (page, pinning order, date pinned, star). Upgrade step 1000 → 1100 converts existing
  pins, keeping their order; pins made before 1.1.0 have no recorded date.
- `@@pin` takes `do=star`, `unstar`, `up`, `down` and `sort`.
- New Dashboard screenshots.

## 1.0.1 (unreleased)

- Uninstalling now takes the Pinned pages box off every Dashboard (in any column) and forgets who got it, so
  installing again gives everyone the box at their next sign-in. Pins are kept.
- The Pinned pages box shows only in sites that have the add-on installed.
- The uninstall profile is hidden from the add-on lists.
- `@@pin` accepts only a single `uid` and `do` value.
- The "Unpin …" label in the box can be translated (message id `unpin_page`).
- Tests (`pip install -e ".[test]"`, then `zope-testrunner --test-path src -s collective.pins`), and a GitHub
  Actions workflow running them on Plone 6.2.
- License (GPL-2.0-only) and package metadata.
- Screenshots in the README.

## 1.0.0

- First release: Pin / Unpin button, Pinned pages Dashboard portlet, box added to the Dashboard at first sign-in,
  uninstall profile.

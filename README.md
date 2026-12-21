# collective.pins

Personal pinned pages for Plone 6 Classic.

- **Pin / Unpin** button under the title of every page a signed-in person can open.
- **Pinned pages** box (portlet) for the Dashboard: that person's pins, newest first, each with a × to unpin. It is
  added to each person's Dashboard once, the first time they sign in after the add-on is installed; they can move or
  remove it like any other Dashboard portlet.
- Pins are private: stored per user id in the site, not in member properties. The box lists only pages the person
  can still open, so pins to pages they lost access to are hidden, not shown.

## Screenshots

The **Pin** button under a page's title:

![A page with the Pin button under its title](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pin-button.png)

After pinning, the button turns into **Unpin**:

![The same page after pinning, with a confirmation message and the Unpin button](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pinned.png)

The **Pinned pages** box on the Dashboard, with each page's section and a × to unpin:

![A Dashboard with the Pinned pages box next to Recent Changes](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/dashboard.png)

## Compatibility

Written for and tested with Plone 6.2 (Classic UI) on Python 3.13. Needs `Products.CMFPlone`, `plone.api` and
`plone.app.portlets`.

## Install

1. Add `collective.pins` to your Plone environment, for example from git:

   ```
   pip install "collective.pins @ git+https://github.com/collective/collective.pins.git@<tag-or-commit>"
   ```

   The package registers itself with `z3c.autoinclude`, so no ZCML include is needed. Restart the instance.
2. In the site: **Site Setup › Add-ons**, activate **Pinned pages (collective.pins)**.

Uninstall the same way in **Site Setup › Add-ons**. Uninstalling takes the Pinned pages box off every Dashboard;
installing again gives everyone the box at their next sign-in. Stored pins are kept in the site's annotations, so
they come back if the add-on is installed again.

## Several sites in one Zope

The code is loaded by every Plone site in the Zope, but everything visible (button, `@@pin`, the Dashboard box,
the sign-in hook) is bound to the add-on's browser layer. A site that has not activated the add-on, or has
uninstalled it, shows nothing and stores nothing.

## Reference

| | |
|---|---|
| Profile | `collective.pins:default` (uninstall: `collective.pins:uninstall`) |
| Browser layer | `collective.pins.interfaces.IPinsLayer` |
| Viewlet | `collective.pins.button` in `plone.belowcontenttitle` (a form with CSS class `pins-button`) |
| View | `@@pin` on the site root (POST, CSRF-protected) |
| Portlet | `collective.pins.PinnedPages`, Dashboard only |
| Storage | site annotations `collective.pins` (user id → page UIDs) and `collective.pins.dashboard` (who got the box) |
| API | `collective.pins.pins`: `get_pins`, `is_pinned`, `pin`, `unpin`, `add_box_to_dashboard(userid)`, `remove_box_from_dashboards()` |

`add_box_to_dashboard` is useful in an upgrade step to give existing accounts the box without waiting for their next
sign-in.

The viewlet name, the `pins-button` class and `add_box_to_dashboard` are kept stable across versions, so templates
and upgrade steps can rely on them.

## Tests

```
pip install -c https://dist.plone.org/release/6.2-latest/constraints.txt -e ".[test]"
zope-testrunner --test-path src -s collective.pins
```

## License

GPL-2.0-only. See `LICENSE`.

## Changes

See `CHANGES.md`.

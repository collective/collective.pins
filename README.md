# collective.pins

Personal pinned pages for Plone 6 Classic.

- **Pin / Unpin** button under the title of every page a signed-in person can open.
- **Pinned pages** box (portlet) for the Dashboard: that person's pins, each with a × to unpin. It is added to each
  person's Dashboard once, the first time they sign in after the add-on is installed; they can move or remove it like
  any other Dashboard portlet.
- **Stars:** the ☆ next to a pin stars it. Starred pins stay at the top of the box, whatever the order.
- **Order:** each person picks how their box is sorted: *My order* (arranged with the ↑ ↓ buttons; new pins go on
  top), *Name, A to Z*, *Name, Z to A*, *Pinned, newest first* or *Pinned, oldest first*. The box remembers the choice.
  Sorting by date shows when each page was pinned.
- Pins are private: stored per user id in the site, not in member properties. The box lists only pages the person
  can still open, so pins to pages they lost access to are hidden, not shown.

## Screenshots

The **Pin** button under a page's title:

![A page with the Pin button under its title](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pin-button.png)

After pinning, the button turns into **Unpin**:

![The same page after pinning, with a confirmation message and the Unpin button](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pinned.png)

The **Pinned pages** box on the Dashboard in *My order*: a starred page on top, ↑ ↓ to arrange the others, × to unpin,
and the **Order** menu:

![The Pinned pages box with a starred page, up and down buttons, and the Order menu set to My order](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/dashboard.png)

The same box sorted by **Pinned, newest first**, showing when each page was pinned (the starred page stays on top):

![The Pinned pages box sorted by date pinned, each page with its pinned date](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/dashboard-sorted.png)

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

**Upgrading from 1.0.x:** after updating the package and restarting, Site Setup › Add-ons shows an upgrade for
Pinned pages; run it. It keeps everyone's pins in the same order. Pins made before 1.1.0 have no recorded date, so the
box shows no "Pinned" date for them, but sorting by date still puts them in the order they were pinned.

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
| View | `@@pin` on the site root (POST, CSRF-protected): `do=pin`, `unpin`, `star`, `unstar`, `up`, `down` with `uid`; `do=sort` with `sort` |
| Portlet | `collective.pins.PinnedPages`, Dashboard only |
| Storage | site annotations `collective.pins` (user id → pin records: `uid`, `seq`, `pinned`, `starred`), `collective.pins.sort` (user id → order) and `collective.pins.dashboard` (who got the box) |
| Sort modes | `manual`, `title`, `title-desc`, `newest`, `oldest` (`collective.pins.pins.SORT_MODES`) |
| API | `collective.pins.pins`: `get_pins`, `get_records`, `is_pinned`, `pin`, `unpin`, `set_starred`, `move`, `get_sort`, `set_sort`, `order_records`, `add_box_to_dashboard(userid)`, `remove_box_from_dashboards()` |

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

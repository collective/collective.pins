# collective.pins

Personal pinned pages for Plone 6, in Classic UI and in Volto.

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

These come from a small demo site in Classic UI with the Barceloneta theme. Its pages (*Leave policy*,
*Expense claims*, *VPN setup*, *Office opening hours*) and the user *Alice Martin* are sample content, not part of the
add-on. On the Dashboard, the *Recent Changes* box and the "…'s dashboard" heading are Plone's own; the add-on adds
the *Pinned pages* box.

The **Pin** button under a page's title:

![A page with the Pin button under its title](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pin-button.png)

After pinning, the button turns into **Unpin**:

![The same page after pinning, with a confirmation message and the Unpin button](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/pinned.png)

The **Pinned pages** box on the Dashboard in *My order*: a starred page on top, ↑ ↓ to arrange the others, × to unpin,
and the **Order** menu:

![The Pinned pages box with a starred page, up and down buttons, and the Order menu set to My order](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/dashboard.png)

The same box sorted by **Pinned, newest first**, showing when each page was pinned (the starred page stays on top):

![The Pinned pages box sorted by date pinned, each page with its pinned date](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/dashboard-sorted.png)

## Use with Volto

Volto shows none of the Classic parts above; it needs the Volto add-on
[`@plone-collective/volto-pins`](https://www.npmjs.com/package/@plone-collective/volto-pins), which lives in this
repository under `frontend/`. With collective.pins on the backend it gives:

- a **Pin / Unpin** button above the content of every page, for signed-in people;
- a **Pinned pages** block that editors can put on any page: each signed-in visitor sees their own pins there,
  visitors who aren't signed in see nothing;
- a **Pinned pages** page at `/pinned-pages`, linked from the toolbar's personal menu.

Stars, the Order menu and ↑ ↓ work as in Classic UI. Both use the same stored pins, so a site keeps everyone's pins
when it moves from Classic UI to Volto.

To install, add `collective.pins` to the backend as below, then `@plone-collective/volto-pins` to the Volto project
(its dependencies and add-ons list); see [its README](frontend/packages/volto-pins/README.md). The backend needs
`plone.restapi`, which every Volto site has.

The screenshots below come from the test site that the end-to-end test creates (`frontend/e2e/make_site.py`);
its pages, such as *Leave policy* and *My shortcuts*, are sample content, not part of the add-on.

The **Pin** button above a page's content (here it reads *Unpin*, because the page is already pinned):

![The Pin button above a page's content in Volto](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/volto-pin-button.png)

A **Pinned pages block** on a page. *My shortcuts* is just the sample page the block was added to: editors can add
the block to any page. Its heading is *Pinned pages* unless the editor sets another one in the block's settings.

![A Pinned pages block on a sample page called My shortcuts](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/volto-block.png)

The **Pinned pages** page at `/pinned-pages`, sorted by date pinned. This page is part of the add-on; it is the same
on every site.

![The Pinned pages page in Volto, sorted by date pinned](https://raw.githubusercontent.com/collective/collective.pins/main/docs/screenshots/volto-pinned-sorted.png)

## Compatibility

Written for and tested with Plone 6.2 (Classic UI) on Python 3.13. Needs `Products.CMFPlone`, `plone.api` and
`plone.app.portlets`.

## Install

1. Add `collective.pins` to your Plone environment:

   ```
   pip install collective.pins
   ```

   or add it to your project's dependencies.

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
| REST API | `@pins` on the site root, signed-in people only (see below) |
| Storage | site annotations `collective.pins` (user id → pin records: `uid`, `seq`, `pinned`, `starred`), `collective.pins.sort` (user id → order) and `collective.pins.dashboard` (who got the box) |
| Sort modes | `manual`, `title`, `title-desc`, `newest`, `oldest` (`collective.pins.pins.SORT_MODES`) |
| API | `collective.pins.pins`: `get_pins`, `get_records`, `is_pinned`, `pin`, `unpin`, `set_starred`, `move`, `get_sort`, `set_sort`, `order_records`, `add_box_to_dashboard(userid)`, `remove_box_from_dashboards()` |

`add_box_to_dashboard` is useful in an upgrade step to give existing accounts the box without waiting for their next
sign-in.

The viewlet name, the `pins-button` class and `add_box_to_dashboard` are kept stable across versions, so templates
and upgrade steps can rely on them.

### REST API

Used by the Volto add-on; any client can use it. Each call answers with the signed-in person's whole list, in
display order, so a client can replace its list with the answer.

| Call | Does |
|---|---|
| `GET @pins` | the person's pins they can open, with `sort` and `sort_modes` |
| `POST @pins` `{"uid": "…"}` | pin a page (one they can open) |
| `PATCH @pins` `{"uid": "…", "starred": true}` | star or unstar |
| `PATCH @pins` `{"uid": "…", "move": "up"}` | move up or down in their own order |
| `PATCH @pins` `{"sort": "title"}` | choose the order |
| `DELETE @pins/<uid>` | unpin |

Each item has `@id`, `UID`, `title`, `path`, `section`, `starred`, `pinned` (ISO date, or `null` for pins from
before 1.1.0), `can_up` and `can_down`. Anonymous requests get 401; bad input gets 400.

## Tests

Backend:

```
pip install -c https://dist.plone.org/release/6.2-latest/constraints.txt -e ".[test]"
zope-testrunner --test-path src -s collective.pins
```

Volto add-on (unit tests, and an end-to-end test against a running backend): see
[`frontend/README.md`](frontend/README.md).

## License

GPL-2.0-only. See `LICENSE`.

## Changes

See `CHANGES.md`.

"""The Pinned pages box (portlet) for the Dashboard."""

from plone import api
from plone.app.portlets.portlets import base
from plone.protect.authenticator import createToken
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from collective.pins import _
from collective.pins.interfaces import IPinnedPagesPortlet
from collective.pins.interfaces import IPinsLayer
from collective.pins.pins import get_records
from collective.pins.pins import get_sort
from collective.pins.pins import order_records
from DateTime import DateTime
from zope.i18n import translate
from zope.interface import implementer


@implementer(IPinnedPagesPortlet)
class Assignment(base.Assignment):
    title = _("Pinned pages")


class Renderer(base.Renderer):
    render = ViewPageTemplateFile("portlet.pt")

    @property
    def available(self):
        # Bound to the browser layer, so a box left on a Dashboard in a site without the add-on stays hidden.
        return IPinsLayer.providedBy(self.request) and not api.user.is_anonymous()

    SORT_LABELS = (
        ("manual", _("sort_manual", default="My order")),
        ("title", _("sort_title", default="Name, A to Z")),
        ("title-desc", _("sort_title_desc", default="Name, Z to A")),
        ("newest", _("sort_newest", default="Pinned, newest first")),
        ("oldest", _("sort_oldest", default="Pinned, oldest first")),
    )

    def mode(self):
        return get_sort(api.user.get_current().getId())

    def sort_options(self):
        mode = self.mode()
        return [{"value": value, "label": label, "selected": value == mode} for value, label in self.SORT_LABELS]

    def _label(self, msgid, default, title):
        return translate(_(msgid, default=default, mapping={"title": title}), context=self.request)

    def items(self):
        """The user's pins they can still open, in display order (starred first, then their chosen order)."""
        records = get_records(api.user.get_current().getId())
        if not records:
            return []
        brains = {b.UID: b for b in api.content.find(UID=[r["uid"] for r in records])}  # only what they may view
        records = [r for r in records if r["uid"] in brains]
        mode = self.mode()
        records = order_records(records, mode, {uid: b.Title for uid, b in brains.items()})
        found = [brains[r["uid"]] for r in records]
        portal_path = "/".join(api.portal.get().getPhysicalPath())
        parents = set()
        for brain in found:
            path = brain.getPath().split("/")
            parents.update("/".join(path[:i]) for i in range(len(path) - 1, 0, -1))
        parents.discard(portal_path)
        titles = {}
        if parents:
            for b in api.content.find(path={"query": sorted(parents), "depth": 0}):
                titles[b.getPath()] = b.Title
        items = []
        for index, (record, brain) in enumerate(zip(records, found)):
            # Section: nearest folder above with a different title (a section's own start page has its title).
            section = ""
            path = brain.getPath().split("/")
            for i in range(len(path) - 1, 0, -1):
                parent = "/".join(path[:i])
                if parent == portal_path or parent not in titles:
                    break
                if titles[parent] != brain.Title:
                    section = titles[parent]
                    break
            title = brain.Title or brain.getId
            starred = bool(record["starred"])
            # Up / down only in the person's own order, and only within the starred or unstarred group.
            same_before = index > 0 and bool(records[index - 1]["starred"]) == starred
            same_after = index + 1 < len(records) and bool(records[index + 1]["starred"]) == starred
            pinned = ""
            if mode in ("newest", "oldest") and record["pinned"] is not None:
                pinned = translate(
                    _("pinned_on", default="Pinned ${date}",
                      mapping={"date": api.portal.get_localized_time(datetime=DateTime(record["pinned"]))}),
                    context=self.request,
                )
            items.append({
                "uid": brain.UID,
                "title": title,
                "url": brain.getURL(),
                "section": section,
                "starred": starred,
                "pinned": pinned,
                "can_up": mode == "manual" and same_before,
                "can_down": mode == "manual" and same_after,
                "manual": mode == "manual",
                "unpin_label": self._label("unpin_page", "Unpin ${title}", title),
                "star_label": self._label("unstar_page" if starred else "star_page",
                                          "Unstar ${title}" if starred else "Star ${title}", title),
                "up_label": self._label("move_up", "Move ${title} up", title),
                "down_label": self._label("move_down", "Move ${title} down", title),
            })
        return items

    def pin_url(self):
        return api.portal.get().absolute_url() + "/@@pin"

    def came_from(self):
        return self.request.get("ACTUAL_URL", "")

    def token(self):
        return createToken()


class AddForm(base.NullAddForm):
    def create(self):
        return Assignment()

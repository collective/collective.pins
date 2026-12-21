"""The Pinned pages box (portlet) for the Dashboard."""

from plone import api
from plone.app.portlets.portlets import base
from plone.protect.authenticator import createToken
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from collective.pins import _
from collective.pins.interfaces import IPinnedPagesPortlet
from collective.pins.interfaces import IPinsLayer
from collective.pins.pins import get_pins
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

    def items(self):
        """The user's pins they can still open, newest first: title, url, section."""
        uids = get_pins(api.user.get_current().getId())
        if not uids:
            return []
        brains = {b.UID: b for b in api.content.find(UID=uids)}  # only what this user may view
        found = [brains[uid] for uid in uids if uid in brains]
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
        for brain in found:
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
            unpin_label = translate(
                _("unpin_page", default="Unpin ${title}", mapping={"title": title}), context=self.request
            )
            items.append({"uid": brain.UID, "title": title, "url": brain.getURL(), "section": section,
                          "unpin_label": unpin_label})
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

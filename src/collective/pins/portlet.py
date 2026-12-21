"""The Pinned pages box (portlet) for the Dashboard."""

from plone import api
from plone.app.portlets.portlets import base
from plone.protect.authenticator import createToken
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from collective.pins import _
from collective.pins.interfaces import IPinnedPagesPortlet
from collective.pins.interfaces import IPinsLayer
from collective.pins.listing import visible_pins
from collective.pins.pins import get_sort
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
        mode = self.mode()
        items = []
        for pin in visible_pins(api.user.get_current().getId()):
            title = pin["title"]
            starred = pin["starred"]
            pinned = ""
            if mode in ("newest", "oldest") and pin["pinned"] is not None:
                pinned = translate(
                    _("pinned_on", default="Pinned ${date}",
                      mapping={"date": api.portal.get_localized_time(datetime=DateTime(pin["pinned"]))}),
                    context=self.request,
                )
            items.append(dict(
                pin,
                pinned=pinned,
                manual=mode == "manual",
                unpin_label=self._label("unpin_page", "Unpin ${title}", title),
                star_label=self._label("unstar_page" if starred else "star_page",
                                       "Unstar ${title}" if starred else "Star ${title}", title),
                up_label=self._label("move_up", "Move ${title} up", title),
                down_label=self._label("move_down", "Move ${title} down", title),
            ))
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

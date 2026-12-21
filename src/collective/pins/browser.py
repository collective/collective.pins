"""The Pin / Unpin button under a page's title, and the view its form posts to."""

from plone import api
from plone.app.layout.viewlets.common import ViewletBase
from plone.base.interfaces import IPloneSiteRoot
from plone.protect import CheckAuthenticator
from plone.protect.authenticator import createToken
from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from collective.pins import _
from collective.pins.pins import get_pins
from collective.pins.pins import is_pinned
from collective.pins.pins import move
from collective.pins.pins import pin
from collective.pins.pins import set_sort
from collective.pins.pins import set_starred
from collective.pins.pins import SORT_MODES
from collective.pins.pins import unpin
from zExceptions import BadRequest
from zExceptions import Unauthorized


class PinViewlet(ViewletBase):
    index = ViewPageTemplateFile("pin_viewlet.pt")

    def update(self):
        super().update()
        self.uid = None
        if api.user.is_anonymous():
            return
        uid = getattr(self.context, "UID", None)
        uid = uid() if callable(uid) else None
        if not uid or IPloneSiteRoot.providedBy(self.context):
            return
        self.uid = uid
        self.pinned = is_pinned(api.user.get_current().getId(), uid)

    def available(self):
        return bool(self.uid)

    def render(self):
        return self.index() if self.available() else ""

    def pin_url(self):
        return api.portal.get().absolute_url() + "/@@pin"

    def came_from(self):
        return self.request.get("ACTUAL_URL", "") or self.context.absolute_url()

    def token(self):
        return createToken()


class PinView(BrowserView):
    """POST do=…, uid, came_from, _authenticator. Changes only the signed-in person's own pins.

    do: pin, unpin, star, unstar, up, down (with uid), or sort (with sort=one of SORT_MODES).
    """

    ACTIONS = ("pin", "unpin", "star", "unstar", "up", "down", "sort")

    def __call__(self):
        if self.request.get("REQUEST_METHOD") != "POST":
            raise BadRequest("POST only")
        CheckAuthenticator(self.request)
        if api.user.is_anonymous():
            raise Unauthorized("Sign in to pin pages")
        userid = api.user.get_current().getId()
        form = self.request.form
        uid = form.get("uid", "")
        action = form.get("do", "")
        mode = form.get("sort", "")
        if not all(isinstance(value, str) for value in (uid, action, mode)):
            raise BadRequest("uid, do and sort must be single values")
        if action not in self.ACTIONS:
            raise BadRequest("do must be one of " + ", ".join(self.ACTIONS))
        message = None
        if action == "pin":
            # Only something this person can open (a catalog search is limited to what they may view).
            if not uid or not api.content.find(UID=uid):
                raise BadRequest("Unknown page")
            pin(userid, uid)
            message = _("Pinned to your dashboard.")
        elif action == "unpin":
            unpin(userid, uid)
            message = _("Unpinned.")
        elif action in ("star", "unstar"):
            set_starred(userid, uid, action == "star")
        elif action in ("up", "down"):
            visible = {b.UID for b in api.content.find(UID=get_pins(userid))} if get_pins(userid) else set()
            move(userid, uid, action, visible=visible)
        else:
            if mode not in SORT_MODES:
                raise BadRequest("sort must be one of " + ", ".join(SORT_MODES))
            set_sort(userid, mode)
        if message is not None:
            api.portal.show_message(message, request=self.request)
        came_from = form.get("came_from", "")
        portal_url = api.portal.get_tool("portal_url")
        if not came_from or not portal_url.isURLInPortal(came_from):
            came_from = api.portal.get().absolute_url() + "/dashboard"
        self.request.response.redirect(came_from)
        return ""

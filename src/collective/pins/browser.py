"""The Pin / Unpin button under a page's title, and the view its form posts to."""

from plone import api
from plone.app.layout.viewlets.common import ViewletBase
from plone.base.interfaces import IPloneSiteRoot
from plone.protect import CheckAuthenticator
from plone.protect.authenticator import createToken
from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from collective.pins import _
from collective.pins.pins import is_pinned
from collective.pins.pins import pin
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
    """POST uid, do=pin|unpin, came_from, _authenticator. Changes only the signed-in person's own pins."""

    def __call__(self):
        if self.request.get("REQUEST_METHOD") != "POST":
            raise BadRequest("POST only")
        CheckAuthenticator(self.request)
        if api.user.is_anonymous():
            raise Unauthorized("Sign in to pin pages")
        userid = api.user.get_current().getId()
        uid = self.request.form.get("uid", "")
        action = self.request.form.get("do", "")
        if not isinstance(uid, str) or not isinstance(action, str):
            raise BadRequest("uid and do must be single values")
        if action == "pin":
            # Only something this person can open (a catalog search is limited to what they may view).
            if not uid or not api.content.find(UID=uid):
                raise BadRequest("Unknown page")
            pin(userid, uid)
            message = _("Pinned to your dashboard.")
        elif action == "unpin":
            unpin(userid, uid)
            message = _("Unpinned.")
        else:
            raise BadRequest("do must be pin or unpin")
        api.portal.show_message(message, request=self.request)
        came_from = self.request.form.get("came_from", "")
        portal_url = api.portal.get_tool("portal_url")
        if not came_from or not portal_url.isURLInPortal(came_from):
            came_from = api.portal.get().absolute_url() + "/dashboard"
        self.request.response.redirect(came_from)
        return ""

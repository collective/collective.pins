"""REST API for Volto (and any other client): ``@pins`` on the site root.

GET     @pins           the signed-in person's pins they can open, in display order, and their sort mode
POST    @pins           {"uid": ...}                     pin a page (one they can open)
PATCH   @pins           {"uid": ..., "starred": bool}    star / unstar
                        {"uid": ..., "move": "up"|"down"} move in their own order
                        {"sort": one of SORT_MODES}       choose the order
DELETE  @pins/<uid>                                      unpin

Every call answers with the same body as GET, so a client can replace its list with the answer.
Only the signed-in person's own pins are read or changed; anonymous requests get 401.
"""

from collective.pins.listing import visible_pins
from collective.pins.pins import get_pins
from collective.pins.pins import get_sort
from collective.pins.pins import move
from collective.pins.pins import pin
from collective.pins.pins import set_sort
from collective.pins.pins import set_starred
from collective.pins.pins import SORT_MODES
from collective.pins.pins import unpin
from plone import api
from plone.protect.interfaces import IDisableCSRFProtection
from plone.restapi.deserializer import json_body
from plone.restapi.services import Service
from zExceptions import BadRequest
from zExceptions import Unauthorized
from zope.interface import alsoProvides
from zope.interface import implementer
from zope.publisher.interfaces import IPublishTraverse


class PinsService(Service):
    def userid(self):
        if api.user.is_anonymous():
            raise Unauthorized("Sign in to use pins")
        return api.user.get_current().getId()

    def body(self, userid):
        portal = api.portal.get()
        return {
            "@id": portal.absolute_url() + "/@pins",
            "sort": get_sort(userid),
            "sort_modes": list(SORT_MODES),
            "items": [
                {
                    "@id": item["url"],
                    "UID": item["uid"],
                    "title": item["title"],
                    "path": item["path"],
                    "section": item["section"],
                    "starred": item["starred"],
                    "pinned": item["pinned"].isoformat() if item["pinned"] is not None else None,
                    "can_up": item["can_up"],
                    "can_down": item["can_down"],
                }
                for item in visible_pins(userid, portal)
            ],
        }

    def write(self):
        # Token-authenticated JSON requests, like plone.restapi's own write services.
        alsoProvides(self.request, IDisableCSRFProtection)
        return self.userid()


class PinsGet(PinsService):
    def reply(self):
        return self.body(self.userid())


class PinsPost(PinsService):
    def reply(self):
        userid = self.write()
        uid = json_body(self.request).get("uid")
        # Only something this person can open (a catalog search is limited to what they may view).
        if not isinstance(uid, str) or not uid or not api.content.find(UID=uid):
            raise BadRequest("uid must be the UID of a page you can open")
        pin(userid, uid)
        return self.body(userid)


class PinsPatch(PinsService):
    def reply(self):
        userid = self.write()
        data = json_body(self.request)
        if not isinstance(data, dict):
            raise BadRequest("Send a JSON object")
        if "sort" in data:
            if data["sort"] not in SORT_MODES:
                raise BadRequest("sort must be one of " + ", ".join(SORT_MODES))
            set_sort(userid, data["sort"])
        uid = data.get("uid")
        if "starred" in data or "move" in data:
            if not isinstance(uid, str) or uid not in get_pins(userid):
                raise BadRequest("uid must be one of your pins")
        if "starred" in data:
            if not isinstance(data["starred"], bool):
                raise BadRequest("starred must be true or false")
            set_starred(userid, uid, data["starred"])
        if "move" in data:
            if data["move"] not in ("up", "down"):
                raise BadRequest("move must be up or down")
            visible = {item["uid"] for item in visible_pins(userid)}
            move(userid, uid, data["move"], visible=visible)
        if not {"sort", "starred", "move"} & set(data):
            raise BadRequest("Send sort, or uid with starred or move")
        return self.body(userid)


@implementer(IPublishTraverse)
class PinsDelete(PinsService):
    def __init__(self, context, request):
        super().__init__(context, request)
        self.params = []

    def publishTraverse(self, request, name):
        self.params.append(name)
        return self

    def reply(self):
        userid = self.write()
        if len(self.params) != 1:
            raise BadRequest("Use DELETE @pins/<uid>")
        unpin(userid, self.params[0])
        return self.body(userid)

"""Give each person the Pinned pages box on their Dashboard when they sign in (once)."""

from plone import api
from collective.pins.interfaces import IPinsLayer
from collective.pins.pins import add_box_to_dashboard
from zope.globalrequest import getRequest

import logging


logger = logging.getLogger("collective.pins")


def user_logged_in(event):
    request = getRequest()
    # Only in a site that installed the add-on; a sign-in to any other site in the Zope does nothing.
    if request is None or not IPinsLayer.providedBy(request):
        return
    user = event.object
    userid = user.getId() if user is not None else None
    if not userid:
        return
    try:
        if add_box_to_dashboard(userid, api.portal.get()):
            logger.info("Pinned pages box added to the dashboard of %s", userid)
    except Exception:  # never stop a sign-in because of the dashboard
        logger.exception("Could not add the Pinned pages box for %s", userid)

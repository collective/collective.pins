"""Each person's pinned pages, stored in the site (not in member properties).

An annotation on the site root holds an OOBTree: user id -> PersistentList of content UIDs, newest first.
A second OOTreeSet remembers whose Dashboard already got the Pinned pages box, so someone who removes it
doesn't get it back.
"""

from BTrees.OOBTree import OOBTree
from BTrees.OOBTree import OOTreeSet
from persistent.list import PersistentList
from plone import api
from plone.app.portlets.storage import UserPortletAssignmentMapping
from plone.portlets.constants import USER_CATEGORY
from plone.portlets.interfaces import IPortletManager
from zope.annotation.interfaces import IAnnotations
from zope.component import queryUtility
from zope.container.interfaces import INameChooser


PINS_KEY = "collective.pins"
DASHBOARD_KEY = "collective.pins.dashboard"
DASHBOARD_COLUMN = "plone.dashboard1"
DASHBOARD_COLUMNS = ("plone.dashboard1", "plone.dashboard2", "plone.dashboard3", "plone.dashboard4")


def _store(portal, create=False):
    annotations = IAnnotations(portal)
    store = annotations.get(PINS_KEY)
    if store is None and create:
        store = annotations[PINS_KEY] = OOBTree()
    return store


def get_pins(userid, portal=None):
    """UIDs the user pinned, newest first (may include pages they can no longer open)."""
    store = _store(portal or api.portal.get())
    if store is None:
        return []
    return list(store.get(userid, ()))


def is_pinned(userid, uid, portal=None):
    return uid in get_pins(userid, portal)


def pin(userid, uid, portal=None):
    store = _store(portal or api.portal.get(), create=True)
    pins = store.get(userid)
    if pins is None:
        pins = store[userid] = PersistentList()
    if uid in pins:
        return False
    pins.insert(0, uid)
    return True


def unpin(userid, uid, portal=None):
    store = _store(portal or api.portal.get())
    pins = store.get(userid) if store is not None else None
    if not pins or uid not in pins:
        return False
    pins.remove(uid)
    return True


def add_box_to_dashboard(userid, portal=None):
    """Put the Pinned pages box at the top of the user's first Dashboard column, once per user.

    Returns True if it was added now.
    """
    from collective.pins.portlet import Assignment

    portal = portal or api.portal.get()
    annotations = IAnnotations(portal)
    done = annotations.get(DASHBOARD_KEY)
    if done is not None and userid in done:
        return False
    column = queryUtility(IPortletManager, name=DASHBOARD_COLUMN, context=portal)
    if column is None:
        return False
    if done is None:
        done = annotations[DASHBOARD_KEY] = OOTreeSet()
    category = column[USER_CATEGORY]
    mapping = category.get(userid)
    if mapping is None:
        mapping = category[userid] = UserPortletAssignmentMapping(
            manager=DASHBOARD_COLUMN, category=USER_CATEGORY, name=userid
        )
    done.insert(userid)
    if any(isinstance(a, Assignment) for a in mapping.values()):
        return False
    assignment = Assignment()
    name = INameChooser(mapping).chooseName(None, assignment)
    mapping[name] = assignment
    order = list(mapping.keys())
    order.remove(name)
    mapping.updateOrder([name] + order)
    return True


def remove_box_from_dashboards(portal=None):
    """Take the Pinned pages box off every Dashboard (any column) and forget who got it.

    Used on uninstall, so no Dashboard keeps a box whose add-on is gone; installing again gives everyone the box
    at their next sign-in. Pins themselves are kept. Returns the number of boxes removed.
    """
    from collective.pins.portlet import Assignment

    portal = portal or api.portal.get()
    removed = 0
    for name in DASHBOARD_COLUMNS:
        column = queryUtility(IPortletManager, name=name, context=portal)
        if column is None:
            continue
        category = column.get(USER_CATEGORY)
        if category is None:
            continue
        for mapping in category.values():
            for key in [k for k, a in mapping.items() if isinstance(a, Assignment)]:
                del mapping[key]
                removed += 1
    annotations = IAnnotations(portal)
    if DASHBOARD_KEY in annotations:
        del annotations[DASHBOARD_KEY]
    return removed

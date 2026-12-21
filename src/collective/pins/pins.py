"""Each person's pinned pages, stored in the site (not in member properties).

An annotation on the site root holds an OOBTree: user id -> PersistentList of pin records, in the person's own
order (top first). Each record is a PersistentMapping:

- ``uid``: the page's UID
- ``seq``: pinning order, 1 for the person's first pin; "date pinned" sorting uses it
- ``pinned``: when it was pinned (UTC datetime), or None for pins made before 1.1.0
- ``starred``: starred pins are listed first, whatever the order

A second OOBTree holds each person's chosen order for the box (see SORT_MODES). A third OOTreeSet remembers whose
Dashboard already got the Pinned pages box, so someone who removes it doesn't get it back.

Lists stored by 1.0.x hold bare UIDs (newest first); readers accept them, writers and the 1100 upgrade step turn
them into records.
"""

from BTrees.OOBTree import OOBTree
from BTrees.OOBTree import OOTreeSet
from datetime import datetime
from datetime import timezone
from persistent.list import PersistentList
from persistent.mapping import PersistentMapping
from plone import api
from plone.app.portlets.storage import UserPortletAssignmentMapping
from plone.portlets.constants import USER_CATEGORY
from plone.portlets.interfaces import IPortletManager
from zope.annotation.interfaces import IAnnotations
from zope.component import queryUtility
from zope.container.interfaces import INameChooser


PINS_KEY = "collective.pins"
SORT_KEY = "collective.pins.sort"
DASHBOARD_KEY = "collective.pins.dashboard"
DASHBOARD_COLUMN = "plone.dashboard1"
DASHBOARD_COLUMNS = ("plone.dashboard1", "plone.dashboard2", "plone.dashboard3", "plone.dashboard4")

# Orders a person can choose for their box. Starred pins come first in every one of them.
SORT_MODES = ("manual", "title", "title-desc", "newest", "oldest")
DEFAULT_SORT = "manual"


def _store(portal, create=False, key=PINS_KEY):
    annotations = IAnnotations(portal)
    store = annotations.get(key)
    if store is None and create:
        store = annotations[key] = OOBTree()
    return store


def _legacy_records(items):
    """Records for a list from 1.0.x (bare UIDs, newest first), or a list that is already records."""
    count = len(items)
    return [
        {"uid": item, "seq": count - index, "pinned": None, "starred": False} if isinstance(item, str) else item
        for index, item in enumerate(items)
    ]


def _convert(pins):
    """Turn a 1.0.x list of bare UIDs into records, in place. Returns True if anything changed."""
    if not any(isinstance(item, str) for item in pins):
        return False
    pins[:] = [r if isinstance(r, PersistentMapping) else PersistentMapping(r) for r in _legacy_records(pins)]
    return True


def _user_list(userid, portal, create=False):
    """The stored list for writing (converted from 1.0.x if needed), or None."""
    store = _store(portal, create=create)
    if store is None:
        return None
    pins = store.get(userid)
    if pins is None and create:
        pins = store[userid] = PersistentList()
    if pins is not None:
        _convert(pins)
    return pins


def _index(pins, uid):
    for index, record in enumerate(pins):
        if record["uid"] == uid:
            return index
    return None


def get_records(userid, portal=None):
    """Copies of the user's pin records, in their own order (may include pages they can no longer open)."""
    store = _store(portal or api.portal.get())
    if store is None:
        return []
    return [dict(r) for r in _legacy_records(list(store.get(userid, ())))]


def get_pins(userid, portal=None):
    """UIDs the user pinned, in their own order."""
    return [r["uid"] for r in get_records(userid, portal)]


def is_pinned(userid, uid, portal=None):
    return uid in get_pins(userid, portal)


def pin(userid, uid, portal=None):
    """Pin at the top of the user's own order. Returns False if it was pinned already."""
    pins = _user_list(userid, portal or api.portal.get(), create=True)
    if _index(pins, uid) is not None:
        return False
    seq = max((r["seq"] for r in pins), default=0) + 1
    pins.insert(0, PersistentMapping(uid=uid, seq=seq, pinned=datetime.now(timezone.utc), starred=False))
    return True


def unpin(userid, uid, portal=None):
    pins = _user_list(userid, portal or api.portal.get())
    index = _index(pins, uid) if pins else None
    if index is None:
        return False
    del pins[index]
    return True


def set_starred(userid, uid, starred=True, portal=None):
    """Star or unstar a pin. Returns True if it changed."""
    pins = _user_list(userid, portal or api.portal.get())
    index = _index(pins, uid) if pins else None
    if index is None or bool(pins[index]["starred"]) == bool(starred):
        return False
    pins[index]["starred"] = bool(starred)
    return True


def move(userid, uid, direction, visible=None, portal=None):
    """Move a pin one place up or down in the user's own order, among pins with the same star.

    ``visible`` (UIDs the person can still open) makes the move skip pins hidden from them, so every click
    visibly moves the page. Returns True if it moved.
    """
    if direction not in ("up", "down"):
        raise ValueError(direction)
    pins = _user_list(userid, portal or api.portal.get())
    index = _index(pins, uid) if pins else None
    if index is None:
        return False
    starred = bool(pins[index]["starred"])
    group = [i for i, r in enumerate(pins)
             if bool(r["starred"]) == starred and (visible is None or r["uid"] in visible or i == index)]
    position = group.index(index) + (-1 if direction == "up" else 1)
    if not 0 <= position < len(group):
        return False
    other = group[position]
    pins[index], pins[other] = pins[other], pins[index]
    return True


def get_sort(userid, portal=None):
    store = _store(portal or api.portal.get(), key=SORT_KEY)
    mode = store.get(userid) if store is not None else None
    return mode if mode in SORT_MODES else DEFAULT_SORT


def set_sort(userid, mode, portal=None):
    if mode not in SORT_MODES:
        raise ValueError(mode)
    store = _store(portal or api.portal.get(), create=True, key=SORT_KEY)
    if store.get(userid) == mode:
        return False
    store[userid] = mode
    return True


def order_records(records, mode, titles=None):
    """Records in display order: starred first, then each group by ``mode``.

    ``titles`` maps UID -> title, for sorting by name.
    """
    titles = titles or {}
    if mode in ("title", "title-desc"):
        records = sorted(records, key=lambda r: (titles.get(r["uid"]) or "").casefold(),
                         reverse=mode == "title-desc")
    elif mode in ("newest", "oldest"):
        records = sorted(records, key=lambda r: r["seq"], reverse=mode == "newest")
    else:
        records = list(records)
    return [r for r in records if r["starred"]] + [r for r in records if not r["starred"]]


def convert_all(portal=None):
    """Turn every 1.0.x list into records (the 1100 upgrade step). Returns the number of people converted."""
    store = _store(portal or api.portal.get())
    if store is None:
        return 0
    return sum(1 for pins in store.values() if _convert(pins))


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

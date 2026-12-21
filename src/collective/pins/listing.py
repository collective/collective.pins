"""The pins a person can still open, in display order, with what a list of them shows.

Shared by the Classic Dashboard box and the REST API, so both list exactly the same pins.
"""

from collective.pins.pins import get_records
from collective.pins.pins import get_sort
from collective.pins.pins import order_records
from plone import api


def visible_pins(userid, portal=None):
    """Pins of ``userid`` that the current user may view, starred first, then in the person's chosen order.

    Each item: uid, title, url, section (nearest folder above with a different title, or ""), starred,
    pinned (UTC datetime or None), seq, can_up, can_down (moves possible in the person's own order).
    """
    portal = portal or api.portal.get()
    records = get_records(userid, portal)
    if not records:
        return []
    brains = {b.UID: b for b in api.content.find(UID=[r["uid"] for r in records])}  # only what they may view
    records = [r for r in records if r["uid"] in brains]
    mode = get_sort(userid, portal)
    records = order_records(records, mode, {uid: b.Title for uid, b in brains.items()})
    found = [brains[r["uid"]] for r in records]
    portal_path = "/".join(portal.getPhysicalPath())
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
        section = ""
        path = brain.getPath().split("/")
        for i in range(len(path) - 1, 0, -1):
            parent = "/".join(path[:i])
            if parent == portal_path or parent not in titles:
                break
            if titles[parent] != brain.Title:  # a section's own start page has the section's title
                section = titles[parent]
                break
        starred = bool(record["starred"])
        same_before = index > 0 and bool(records[index - 1]["starred"]) == starred
        same_after = index + 1 < len(records) and bool(records[index + 1]["starred"]) == starred
        items.append({
            "uid": brain.UID,
            "title": brain.Title or brain.getId,
            "url": brain.getURL(),
            "path": brain.getPath()[len(portal_path):] or "/",
            "section": section,
            "starred": starred,
            "pinned": record["pinned"],
            "seq": record["seq"],
            "can_up": mode == "manual" and same_before,
            "can_down": mode == "manual" and same_after,
        })
    return items

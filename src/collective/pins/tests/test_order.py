"""Stars, the person's own order (up / down), sorting, and the 1.0.x -> 1.1.0 upgrade."""

from collective.pins import pins
from collective.pins.browser import PinView
from collective.pins.portlet import Assignment
from collective.pins.portlet import Renderer
from collective.pins.tests.test_pins import Base
from persistent.list import PersistentList
from plone import api
from plone.portlets.interfaces import IPortletManager
from plone.protect.authenticator import createToken
from zExceptions import BadRequest
from zope.component import getUtility


class TestStorage(Base):
    def setUp(self):
        super().setUp()
        for uid in ("a", "b", "c", "d"):
            pins.pin("alice", uid)  # own order now: d c b a

    def test_records(self):
        records = pins.get_records("alice")
        self.assertEqual([r["uid"] for r in records], ["d", "c", "b", "a"])
        self.assertEqual([r["seq"] for r in records], [4, 3, 2, 1])
        self.assertTrue(all(r["pinned"] is not None and not r["starred"] for r in records))

    def test_star(self):
        self.assertTrue(pins.set_starred("alice", "b"))
        self.assertFalse(pins.set_starred("alice", "b"))  # already starred
        self.assertFalse(pins.set_starred("alice", "zz"))  # not pinned
        self.assertTrue(pins.set_starred("alice", "b", False))
        self.assertFalse(any(r["starred"] for r in pins.get_records("alice")))

    def test_move(self):
        self.assertTrue(pins.move("alice", "b", "up"))
        self.assertEqual(pins.get_pins("alice"), ["d", "b", "c", "a"])
        self.assertTrue(pins.move("alice", "d", "down"))
        self.assertEqual(pins.get_pins("alice"), ["b", "d", "c", "a"])
        self.assertFalse(pins.move("alice", "b", "up"))  # already first
        self.assertFalse(pins.move("alice", "a", "down"))  # already last
        self.assertFalse(pins.move("alice", "zz", "up"))
        with self.assertRaises(ValueError):
            pins.move("alice", "a", "sideways")

    def test_move_stays_within_star_group(self):
        pins.set_starred("alice", "d")
        pins.set_starred("alice", "a")  # starred, in own order: d a; unstarred: c b
        self.assertTrue(pins.move("alice", "a", "up"))  # jumps over the unstarred c and b
        self.assertEqual(pins.get_pins("alice"), ["a", "c", "b", "d"])
        self.assertTrue(pins.move("alice", "c", "down"))
        self.assertEqual(pins.get_pins("alice"), ["a", "b", "c", "d"])

    def test_move_skips_pages_the_person_cannot_open(self):
        self.assertTrue(pins.move("alice", "a", "up", visible={"a", "c", "d"}))  # b is hidden: swap with c
        self.assertEqual(pins.get_pins("alice"), ["d", "a", "b", "c"])

    def test_sort_setting(self):
        self.assertEqual(pins.get_sort("alice"), "manual")
        self.assertTrue(pins.set_sort("alice", "title"))
        self.assertFalse(pins.set_sort("alice", "title"))
        self.assertEqual(pins.get_sort("alice"), "title")
        self.assertEqual(pins.get_sort("bob"), "manual")
        with self.assertRaises(ValueError):
            pins.set_sort("alice", "random")

    def test_order_records(self):
        pins.move("alice", "a", "up")  # own order: d c a b
        pins.set_starred("alice", "c")
        records = pins.get_records("alice")
        titles = {"a": "apple", "b": "Banana", "c": "cherry", "d": "Date"}

        def order(mode):
            return [r["uid"] for r in pins.order_records(records, mode, titles)]

        self.assertEqual(order("manual"), ["c", "d", "a", "b"])
        self.assertEqual(order("title"), ["c", "a", "b", "d"])  # case doesn't matter
        self.assertEqual(order("title-desc"), ["c", "d", "b", "a"])
        self.assertEqual(order("newest"), ["c", "d", "b", "a"])
        self.assertEqual(order("oldest"), ["c", "a", "b", "d"])

    def test_unpin_then_pin_again_goes_to_top_as_newest(self):
        pins.unpin("alice", "a")
        pins.pin("alice", "a")
        records = pins.get_records("alice")
        self.assertEqual(records[0]["uid"], "a")
        self.assertEqual(records[0]["seq"], 5)


class TestUpgrade(Base):
    def legacy(self, userid, uids):
        store = pins._store(self.portal, create=True)
        store[userid] = PersistentList(uids)

    def test_reading_legacy_lists(self):
        self.legacy("alice", ["new", "mid", "old"])
        self.assertEqual(pins.get_pins("alice"), ["new", "mid", "old"])
        self.assertTrue(pins.is_pinned("alice", "mid"))
        records = pins.get_records("alice")
        self.assertEqual([r["seq"] for r in records], [3, 2, 1])
        self.assertIsNone(records[0]["pinned"])
        # Reading writes nothing.
        self.assertIsInstance(pins._store(self.portal)["alice"][0], str)

    def test_writing_converts(self):
        self.legacy("alice", ["new", "old"])
        pins.pin("alice", "newer")
        records = pins.get_records("alice")
        self.assertEqual([(r["uid"], r["seq"]) for r in records], [("newer", 3), ("new", 2), ("old", 1)])
        self.assertIsNotNone(records[0]["pinned"])
        self.assertIsNone(records[1]["pinned"])

    def test_upgrade_step(self):
        self.legacy("alice", ["new", "old"])
        self.legacy("bob", [])
        setup = api.portal.get_tool("portal_setup")
        setup.setLastVersionForProfile("collective.pins:default", "1000")
        from Products.GenericSetup.upgrade import listUpgradeSteps

        steps = listUpgradeSteps(setup, "collective.pins:default", "1000")
        self.assertEqual(len(steps), 1)
        setup.upgradeProfile("collective.pins:default")
        self.assertEqual(setup.getLastVersionForProfile("collective.pins:default"), ("1100",))
        stored = pins._store(self.portal)["alice"]
        self.assertEqual([(r["uid"], r["seq"], r["pinned"]) for r in stored], [("new", 2, None), ("old", 1, None)])
        self.assertEqual(pins.convert_all(self.portal), 0)  # nothing left to convert


class TestViewActions(Base):
    def post(self, **form):
        self.request["REQUEST_METHOD"] = "POST"
        form.setdefault("_authenticator", createToken())
        self.request.form.clear()
        self.request.form.update(form)
        for key, value in form.items():
            self.request[key] = value
        return PinView(self.portal, self.request)()

    def setUp(self):
        super().setUp()
        pins.pin("alice", self.doc.UID())
        pins.pin("alice", self.inner.UID())  # own order: inner, doc

    def test_star_unstar(self):
        self.post(uid=self.doc.UID(), do="star")
        self.assertTrue(pins.get_records("alice")[1]["starred"])
        self.post(uid=self.doc.UID(), do="unstar")
        self.assertFalse(pins.get_records("alice")[1]["starred"])

    def test_move(self):
        self.post(uid=self.doc.UID(), do="up")
        self.assertEqual(pins.get_pins("alice"), [self.doc.UID(), self.inner.UID()])
        self.post(uid=self.doc.UID(), do="down")
        self.assertEqual(pins.get_pins("alice"), [self.inner.UID(), self.doc.UID()])

    def test_sort(self):
        self.post(do="sort", sort="title-desc")
        self.assertEqual(pins.get_sort("alice"), "title-desc")
        with self.assertRaises(BadRequest):
            self.post(do="sort", sort="random")
        with self.assertRaises(BadRequest):
            self.post(do="sort", sort=["title", "newest"])
        self.assertEqual(pins.get_sort("alice"), "title-desc")


class TestBox(Base):
    def setUp(self):
        super().setUp()
        for page in (self.inner, self.secret, self.doc):
            pins.pin("alice", page.UID())  # own order: doc, secret (hidden from alice), inner
        manager = getUtility(IPortletManager, name="plone.dashboard1")
        self.renderer = Renderer(self.portal, self.request, None, manager, Assignment())

    def titles(self):
        return [i["title"] for i in self.renderer.items()]

    def test_starred_first_in_every_order(self):
        pins.set_starred("alice", self.inner.UID())
        for mode, expected in [("manual", ["Inner page", "A page"]), ("title", ["Inner page", "A page"]),
                               ("title-desc", ["Inner page", "A page"]), ("newest", ["Inner page", "A page"])]:
            pins.set_sort("alice", mode)
            self.assertEqual(self.titles(), expected, mode)
        pins.set_starred("alice", self.inner.UID(), False)
        pins.set_sort("alice", "title")
        self.assertEqual(self.titles(), ["A page", "Inner page"])
        pins.set_sort("alice", "oldest")
        self.assertEqual(self.titles(), ["Inner page", "A page"])

    def test_up_down_only_in_own_order_and_within_group(self):
        items = self.renderer.items()
        self.assertEqual([(i["can_up"], i["can_down"]) for i in items], [(False, True), (True, False)])
        pins.set_starred("alice", self.doc.UID())
        items = self.renderer.items()  # each alone in its group now
        self.assertEqual([(i["can_up"], i["can_down"]) for i in items], [(False, False), (False, False)])
        pins.set_sort("alice", "title")
        self.assertFalse(any(i["manual"] for i in self.renderer.items()))

    def test_date_shown_only_when_sorting_by_date(self):
        self.assertEqual([i["pinned"] for i in self.renderer.items()], ["", ""])
        pins.set_sort("alice", "newest")
        self.assertTrue(all(i["pinned"].startswith("Pinned ") for i in self.renderer.items()))

    def test_render(self):
        pins.set_starred("alice", self.inner.UID())
        html = self.renderer.render()
        self.assertIn('aria-label="Unstar Inner page"', html)
        self.assertIn('aria-label="Star A page"', html)
        self.assertIn('aria-pressed="true"', html)
        self.assertIn('aria-label="Move A page up"', html)
        self.assertIn('name="sort"', html)
        self.assertIn("Name, A to Z", html)
        self.assertIn('<option value="manual" selected="selected">', html)

    def test_no_sort_menu_for_one_pin(self):
        pins.unpin("alice", self.inner.UID())
        self.assertNotIn('name="sort"', self.renderer.render())

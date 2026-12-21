from collective.pins import pins
from collective.pins.browser import PinView
from collective.pins.browser import PinViewlet
from collective.pins.events import user_logged_in
from collective.pins.interfaces import IPinsLayer
from collective.pins.portlet import Assignment
from collective.pins.portlet import Renderer
from collective.pins.testing import PINS_INTEGRATION_TESTING
from plone import api
from plone.app.testing import login
from plone.app.testing import logout
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.base.utils import get_installer
from plone.browserlayer.utils import registered_layers
from plone.portlets.constants import USER_CATEGORY
from plone.portlets.interfaces import IPortletManager
from plone.portlets.interfaces import IPortletType
from plone.protect.authenticator import createToken
from Products.PlonePAS.events import UserLoggedInEvent
from zExceptions import BadRequest
from zExceptions import Unauthorized
from zope.component import getUtility
from zope.component import queryUtility
from zope.globalrequest import setRequest
from zope.interface import alsoProvides
from zope.interface import noLongerProvides

import unittest


class Base(unittest.TestCase):
    layer = PINS_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        self.request = self.layer["request"]
        alsoProvides(self.request, IPinsLayer)
        setRequest(self.request)
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.doc = api.content.create(self.portal, "Document", id="doc", title="A page")
        self.folder = api.content.create(self.portal, "Folder", id="section", title="Section")
        self.inner = api.content.create(self.folder, "Document", id="inner", title="Inner page")
        for obj in (self.doc, self.folder, self.inner):
            api.content.transition(obj, to_state="published")
        self.secret = api.content.create(self.portal, "Document", id="secret", title="Secret")
        self.secret.manage_permission("View", ["Manager"], acquire=False)
        self.secret.manage_permission("Access contents information", ["Manager"], acquire=False)
        self.secret.reindexObjectSecurity()
        api.user.create(email="alice@example.org", username="alice", password="secret-alice-123")
        login(self.portal, "alice")

    def tearDown(self):
        setRequest(None)

    def dashboard_assignments(self, userid, column="plone.dashboard1"):
        category = getUtility(IPortletManager, name=column)[USER_CATEGORY]
        mapping = category.get(userid)
        return [] if mapping is None else list(mapping.values())


class TestInstall(Base):
    def test_layer_and_portlet_registered(self):
        self.assertIn(IPinsLayer, registered_layers())
        self.assertIsNotNone(queryUtility(IPortletType, name="collective.pins.PinnedPages"))

    def test_uninstall_profile_hidden(self):
        from plone.base.interfaces import INonInstallable
        from zope.component import getAllUtilitiesRegisteredFor

        hidden = [p for u in getAllUtilitiesRegisteredFor(INonInstallable) for p in u.getNonInstallableProfiles()]
        self.assertIn("collective.pins:uninstall", hidden)


class TestStorage(Base):
    def test_pin_unpin_newest_first(self):
        self.assertTrue(pins.pin("alice", "u1"))
        self.assertTrue(pins.pin("alice", "u2"))
        self.assertFalse(pins.pin("alice", "u1"))  # already pinned
        self.assertEqual(pins.get_pins("alice"), ["u2", "u1"])
        self.assertTrue(pins.is_pinned("alice", "u1"))
        self.assertTrue(pins.unpin("alice", "u1"))
        self.assertFalse(pins.unpin("alice", "u1"))
        self.assertEqual(pins.get_pins("alice"), ["u2"])
        self.assertEqual(pins.get_pins("bob"), [])


class TestPinView(Base):
    def post(self, **form):
        self.request["REQUEST_METHOD"] = "POST"
        self.request.method = "POST"
        form.setdefault("_authenticator", createToken())
        self.request.form.clear()
        self.request.form.update(form)
        for key, value in form.items():
            self.request[key] = value
        return PinView(self.portal, self.request)()

    def test_pin_and_unpin(self):
        self.post(uid=self.doc.UID(), do="pin", came_from=self.doc.absolute_url())
        self.assertEqual(pins.get_pins("alice"), [self.doc.UID()])
        self.assertEqual(self.request.response.getHeader("location"), self.doc.absolute_url())
        self.post(uid=self.doc.UID(), do="unpin", came_from=self.doc.absolute_url())
        self.assertEqual(pins.get_pins("alice"), [])

    def test_get_refused(self):
        self.request["REQUEST_METHOD"] = "GET"
        with self.assertRaises(BadRequest):
            PinView(self.portal, self.request)()

    def test_bad_token_refused(self):
        from zExceptions import Forbidden

        with self.assertRaises(Forbidden):
            self.post(uid=self.doc.UID(), do="pin", _authenticator="nope")

    def test_page_user_cannot_open_refused(self):
        with self.assertRaises(BadRequest):
            self.post(uid=self.secret.UID(), do="pin")
        self.assertEqual(pins.get_pins("alice"), [])

    def test_list_values_refused(self):
        with self.assertRaises(BadRequest):
            self.post(uid=[self.doc.UID(), self.inner.UID()], do="pin")

    def test_unknown_action_refused(self):
        with self.assertRaises(BadRequest):
            self.post(uid=self.doc.UID(), do="delete")

    def test_came_from_outside_site_goes_to_dashboard(self):
        self.post(uid=self.doc.UID(), do="pin", came_from="https://elsewhere.example.com/")
        self.assertEqual(self.request.response.getHeader("location"), self.portal.absolute_url() + "/dashboard")

    def test_anonymous_refused(self):
        logout()
        self.request["REQUEST_METHOD"] = "POST"
        self.request.form.update({"uid": self.doc.UID(), "do": "pin", "_authenticator": createToken()})
        self.request["_authenticator"] = self.request.form["_authenticator"]
        with self.assertRaises(Unauthorized):
            PinView(self.portal, self.request)()


class TestViewlet(Base):
    def render(self, context):
        viewlet = PinViewlet(context, self.request, None, None)
        viewlet.update()
        return viewlet.render()

    def test_pin_button(self):
        html = self.render(self.doc)
        self.assertIn('value="pin"', html)
        self.assertIn(self.doc.UID(), html)
        self.assertIn("pins-button", html)

    def test_unpin_button_when_pinned(self):
        pins.pin("alice", self.doc.UID())
        html = self.render(self.doc)
        self.assertIn('value="unpin"', html)
        self.assertNotIn('value="pin"', html)

    def test_nothing_for_anonymous_or_site_root(self):
        self.assertEqual(self.render(self.portal), "")
        logout()
        self.assertEqual(self.render(self.doc), "")


class TestPortlet(Base):
    def renderer(self):
        manager = getUtility(IPortletManager, name="plone.dashboard1")
        return Renderer(self.portal, self.request, None, manager, Assignment())

    def test_items_only_what_user_can_open(self):
        pins.pin("alice", self.doc.UID())
        pins.pin("alice", self.inner.UID())
        pins.pin("alice", self.secret.UID())  # stored directly; the view would refuse it
        items = self.renderer().items()
        self.assertEqual([i["title"] for i in items], ["Inner page", "A page"])
        self.assertEqual(items[0]["section"], "Section")
        self.assertEqual(items[1]["section"], "")

    def test_render_has_translatable_unpin_label(self):
        pins.pin("alice", self.doc.UID())
        html = self.renderer().render()
        self.assertIn('aria-label="Unpin A page"', html)
        self.assertIn("Pinned pages", html)

    def test_empty_message(self):
        self.assertIn("Nothing pinned yet", self.renderer().render())

    def test_hidden_without_layer_or_for_anonymous(self):
        self.assertTrue(self.renderer().available)
        noLongerProvides(self.request, IPinsLayer)
        self.assertFalse(self.renderer().available)
        alsoProvides(self.request, IPinsLayer)
        logout()
        self.assertFalse(self.renderer().available)


class TestDashboardBox(Base):
    def sign_in(self, userid):
        user = api.user.get(userid=userid).getUser()
        user_logged_in(UserLoggedInEvent(user))

    def test_box_added_once_on_top(self):
        self.assertTrue(self.dashboard_assignments("alice"))  # Plone's own default boxes are there already
        self.sign_in("alice")
        boxes = self.dashboard_assignments("alice")
        self.assertIsInstance(boxes[0], Assignment)
        self.assertGreater(len(boxes), 1)
        self.assertEqual(sum(isinstance(a, Assignment) for a in boxes), 1)
        self.sign_in("alice")
        self.assertEqual(sum(isinstance(a, Assignment) for a in self.dashboard_assignments("alice")), 1)

    def test_removed_box_not_given_back(self):
        self.sign_in("alice")
        category = getUtility(IPortletManager, name="plone.dashboard1")[USER_CATEGORY]
        mapping = category["alice"]
        for key in list(mapping.keys()):
            del mapping[key]
        self.sign_in("alice")
        self.assertFalse(any(isinstance(a, Assignment) for a in self.dashboard_assignments("alice")))

    def test_nothing_without_layer(self):
        noLongerProvides(self.request, IPinsLayer)
        self.sign_in("alice")
        self.assertFalse(any(isinstance(a, Assignment) for a in self.dashboard_assignments("alice")))


class TestUninstall(Base):
    def test_uninstall_removes_boxes_keeps_pins(self):
        pins.pin("alice", self.doc.UID())
        self.assertTrue(pins.add_box_to_dashboard("alice"))
        # A box someone moved to another column goes too.
        category = getUtility(IPortletManager, name="plone.dashboard3")[USER_CATEGORY]
        from plone.app.portlets.storage import UserPortletAssignmentMapping

        category["alice"] = UserPortletAssignmentMapping(manager="plone.dashboard3", category=USER_CATEGORY,
                                                         name="alice")
        category["alice"]["moved"] = Assignment()

        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        login(self.portal, "test-user")
        get_installer(self.portal, self.request).uninstall_product("collective.pins")

        self.assertNotIn(IPinsLayer, registered_layers())
        self.assertIsNone(queryUtility(IPortletType, name="collective.pins.PinnedPages"))
        for column in ("plone.dashboard1", "plone.dashboard3"):
            self.assertFalse(any(isinstance(a, Assignment) for a in self.dashboard_assignments("alice", column)))
        self.assertEqual(pins.get_pins("alice"), [self.doc.UID()])
        # Installing again gives the box at the next sign-in.
        get_installer(self.portal, self.request).install_product("collective.pins")
        self.assertTrue(pins.add_box_to_dashboard("alice"))

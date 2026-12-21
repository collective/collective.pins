"""End to end: sign in through the login form, pin a page with the button, see it on the Dashboard, unpin it."""

from collective.pins.testing import PINS_FUNCTIONAL_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import TEST_USER_ID
from plone.testing.zope import Browser

import transaction
import unittest


class TestBrowser(unittest.TestCase):
    layer = PINS_FUNCTIONAL_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.doc = api.content.create(self.portal, "Document", id="handbook", title="Handbook")
        api.content.transition(self.doc, to_state="published")
        api.user.create(email="bob@example.org", username="bob", password="secret-bob-1234")
        transaction.commit()
        self.browser = Browser(self.layer["app"])
        self.browser.handleErrors = False

    def sign_in(self):
        self.browser.open(self.portal.absolute_url() + "/login")
        self.browser.getControl(name="__ac_name").value = "bob"
        self.browser.getControl(name="__ac_password").value = "secret-bob-1234"
        self.browser.getControl(name="buttons.login").click()

    def test_pin_from_page_and_unpin_from_dashboard(self):
        self.sign_in()
        self.browser.open(self.doc.absolute_url())
        self.assertIn("pins-button", self.browser.contents)
        self.browser.getControl(name="do").click()  # the Pin button
        self.assertEqual(self.browser.url, self.doc.absolute_url())
        self.assertIn("Pinned to your dashboard.", self.browser.contents)
        self.assertIn('value="unpin"', self.browser.contents)

        self.browser.open(self.portal.absolute_url() + "/dashboard")
        self.assertIn("portletPinnedPages", self.browser.contents)  # added at sign-in
        self.assertIn("Handbook", self.browser.contents)
        self.browser.getForm(action="@@pin").submit()  # the box's ×
        self.assertIn("Unpinned.", self.browser.contents)
        self.assertIn("Nothing pinned yet", self.browser.contents)

    def test_box_hidden_after_uninstall(self):
        self.sign_in()
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        from plone.base.utils import get_installer

        get_installer(self.portal, self.layer["request"]).uninstall_product("collective.pins")
        transaction.commit()
        self.browser.open(self.portal.absolute_url() + "/dashboard")
        self.assertNotIn("portletPinnedPages", self.browser.contents)
        self.browser.open(self.doc.absolute_url())
        self.assertNotIn("pins-button", self.browser.contents)

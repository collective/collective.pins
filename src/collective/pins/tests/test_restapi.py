"""The @pins REST API, over HTTP, as Volto uses it."""

from collective.pins import pins
from collective.pins.testing import PINS_RESTAPI_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
import requests
import transaction
import unittest


class RelativeSession(requests.Session):
    """A requests session whose URLs are relative to the site."""

    def __init__(self, base_url, test=None):
        super().__init__()
        self.base_url = base_url.rstrip("/") + "/"

    def request(self, method, url, **kwargs):
        return super().request(method, self.base_url + url.lstrip("/"), **kwargs)


class TestPinsAPI(unittest.TestCase):
    layer = PINS_RESTAPI_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        self.url = self.portal.absolute_url()
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.folder = api.content.create(self.portal, "Folder", id="section", title="Section")
        self.doc = api.content.create(self.folder, "Document", id="doc", title="A page")
        self.other = api.content.create(self.portal, "Document", id="other", title="Other page")
        self.secret = api.content.create(self.portal, "Document", id="secret", title="Secret")
        for obj in (self.folder, self.doc, self.other):
            api.content.transition(obj, to_state="published")
        for name in ("alice", "bob"):
            api.user.create(email=f"{name}@example.org", username=name, password=f"{name}-password-123")
        transaction.commit()
        self.alice = self.session("alice")
        self.bob = self.session("bob")
        self.anon = RelativeSession(self.url, test=self)
        self.anon.headers.update({"Accept": "application/json"})

    def tearDown(self):
        for session in (self.alice, self.bob, self.anon):
            session.close()

    def session(self, name):
        session = RelativeSession(self.url, test=self)
        session.headers.update({"Accept": "application/json"})
        session.auth = (name, f"{name}-password-123")
        return session

    def titles(self, response):
        return [item["title"] for item in response.json()["items"]]

    def test_get_empty(self):
        response = self.alice.get("@pins")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["@id"], self.url + "/@pins")
        self.assertEqual(data["items"], [])
        self.assertEqual(data["sort"], "manual")
        self.assertIn("title-desc", data["sort_modes"])

    def test_anonymous_refused(self):
        self.assertEqual(self.anon.get("@pins").status_code, 401)
        self.assertEqual(self.anon.post("@pins", json={"uid": self.doc.UID()}).status_code, 401)

    def test_pin_and_list(self):
        response = self.alice.post("@pins", json={"uid": self.doc.UID()})
        self.assertEqual(response.status_code, 200)
        item = response.json()["items"][0]
        self.assertEqual(item["@id"], self.doc.absolute_url())
        self.assertEqual(item["UID"], self.doc.UID())
        self.assertEqual(item["path"], "/section/doc")
        self.assertEqual(item["section"], "Section")
        self.assertFalse(item["starred"])
        self.assertTrue(item["pinned"].startswith("20"))
        self.alice.post("@pins", json={"uid": self.other.UID()})
        self.assertEqual(self.titles(self.alice.get("@pins")), ["Other page", "A page"])
        # Pins are per person.
        self.assertEqual(self.titles(self.bob.get("@pins")), [])

    def test_pin_refused_for_unknown_or_hidden_pages(self):
        self.assertEqual(self.alice.post("@pins", json={"uid": "nope"}).status_code, 400)
        self.assertEqual(self.alice.post("@pins", json={"uid": self.secret.UID()}).status_code, 400)  # private
        self.assertEqual(self.alice.post("@pins", json={"uid": ["a", "b"]}).status_code, 400)
        self.assertEqual(self.alice.post("@pins", json={}).status_code, 400)

    def test_star_move_sort(self):
        for page in (self.doc, self.other):
            self.alice.post("@pins", json={"uid": page.UID()})  # own order: Other, A page
        response = self.alice.patch("@pins", json={"uid": self.doc.UID(), "starred": True})
        self.assertEqual(self.titles(response), ["A page", "Other page"])
        self.assertTrue(response.json()["items"][0]["starred"])
        self.alice.patch("@pins", json={"uid": self.doc.UID(), "starred": False})
        response = self.alice.patch("@pins", json={"uid": self.doc.UID(), "move": "up"})
        self.assertEqual(self.titles(response), ["A page", "Other page"])
        self.assertEqual([(i["can_up"], i["can_down"]) for i in response.json()["items"]],
                         [(False, True), (True, False)])
        response = self.alice.patch("@pins", json={"sort": "title-desc"})
        self.assertEqual(response.json()["sort"], "title-desc")
        self.assertEqual(self.titles(response), ["Other page", "A page"])
        self.assertFalse(any(i["can_up"] or i["can_down"] for i in response.json()["items"]))

    def test_patch_validation(self):
        self.alice.post("@pins", json={"uid": self.doc.UID()})
        for body in ({"sort": "random"}, {"uid": self.doc.UID(), "starred": "yes"},
                     {"uid": self.doc.UID(), "move": "left"}, {"uid": self.other.UID(), "starred": True},
                     {}, {"uid": self.doc.UID()}):
            self.assertEqual(self.alice.patch("@pins", json=body).status_code, 400, body)
        self.assertEqual(self.alice.get("@pins").json()["sort"], "manual")

    def test_delete(self):
        self.alice.post("@pins", json={"uid": self.doc.UID()})
        response = self.alice.delete("@pins/" + self.doc.UID())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["items"], [])
        self.assertEqual(self.alice.delete("@pins").status_code, 400)

    def test_same_pins_as_classic(self):
        transaction.begin()
        pins.pin("alice", self.other.UID(), self.portal)
        transaction.commit()
        self.assertEqual(self.titles(self.alice.get("@pins")), ["Other page"])

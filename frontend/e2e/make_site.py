"""Create the Plone site the end-to-end test runs against.

Run with:  zconsole run <instance>/etc/zope.conf frontend/e2e/make_site.py
Creates /Volto (plone.volto + collective.pins), a few published pages, a page holding a Pinned pages block,
and the test user alice. Test data only: for a throwaway local instance.
"""

from AccessControl.SecurityManagement import newSecurityManager
from Products.CMFPlone.factory import addPloneSite
from Testing.makerequest import makerequest
from zope.component.hooks import setSite
from zope.globalrequest import setRequest
import transaction
import uuid

app = makerequest(app)  # noqa: F821
admin = app.acl_users.getUserById("admin")
newSecurityManager(None, admin.__of__(app.acl_users))
if "Volto" in app.objectIds():
    app.manage_delObjects(["Volto"])
site = addPloneSite(app, "Volto", title="Intranet", setup_content=False,
                    extension_ids=["plone.app.contenttypes:default", "plone.volto:default", "collective.pins:default"])
setSite(site)
setRequest(app.REQUEST)
from plone import api


def blocks(title, text=""):
    t, p = str(uuid.uuid4()), str(uuid.uuid4())
    data = {t: {"@type": "title"}}
    layout = [t]
    if text:
        data[p] = {"@type": "slate", "value": [{"type": "p", "children": [{"text": text}]}], "plaintext": text}
        layout.append(p)
    return data, {"items": layout}


def make(container, type_, id_, title, text=""):
    obj = api.content.create(container, type_, id=id_, title=title)
    b, l = blocks(title, text)
    obj.blocks, obj.blocks_layout = b, l
    api.content.transition(obj, to_state="published")
    return obj


hr = make(site, "Document", "human-resources", "Human resources")
make(hr, "Document", "leave-policy", "Leave policy",
     "Everyone gets 25 days of paid leave a year, plus public holidays. Ask your manager at least two weeks "
     "ahead for anything longer than three days.")
make(hr, "Document", "expense-claims", "Expense claims", "Submit expense claims within 30 days, with receipts.")
it = make(site, "Document", "it", "IT")
make(it, "Document", "vpn-setup", "VPN setup", "Install the VPN client, then sign in with your usual account.")
make(site, "Document", "office-hours", "Office opening hours", "Monday to Friday, 8:00 to 18:00.")
shortcuts = make(site, "Document", "my-shortcuts", "My shortcuts", "")
t, b = str(uuid.uuid4()), str(uuid.uuid4())
shortcuts.blocks = {t: {"@type": "title"}, b: {"@type": "pinnedPages"}}
shortcuts.blocks_layout = {"items": [t, b]}
api.user.create(email="alice@example.org", username="alice", password="alice-e2e-password",
                properties={"fullname": "Alice Martin"})
transaction.commit()
print("VOLTO SITE OK", sorted(b.getPath() for b in api.content.find(portal_type="Document")))

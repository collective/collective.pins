"""Test layers: a Plone site with collective.pins installed."""

from plone.app.contenttypes.testing import PLONE_APP_CONTENTTYPES_FIXTURE
from plone.app.testing import applyProfile
from plone.app.testing import FunctionalTesting
from plone.app.testing import IntegrationTesting
from plone.app.testing import PloneSandboxLayer
from plone.testing.zope import WSGI_SERVER_FIXTURE


class PinsLayer(PloneSandboxLayer):
    defaultBases = (PLONE_APP_CONTENTTYPES_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        import collective.pins

        self.loadZCML(package=collective.pins)

    def setUpPloneSite(self, portal):
        applyProfile(portal, "plone.restapi:default")  # as in every Volto site
        applyProfile(portal, "collective.pins:default")


PINS_FIXTURE = PinsLayer()
PINS_INTEGRATION_TESTING = IntegrationTesting(bases=(PINS_FIXTURE,), name="collective.pins:Integration")
PINS_FUNCTIONAL_TESTING = FunctionalTesting(bases=(PINS_FIXTURE,), name="collective.pins:Functional")
PINS_RESTAPI_TESTING = FunctionalTesting(bases=(PINS_FIXTURE, WSGI_SERVER_FIXTURE), name="collective.pins:RestAPI")

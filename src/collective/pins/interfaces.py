from plone.portlets.interfaces import IPortletDataProvider
from zope.publisher.interfaces.browser import IDefaultBrowserLayer


class IPinsLayer(IDefaultBrowserLayer):
    """Set on requests to a site that installed the collective.pins profile; other sites never have it."""


class IPinnedPagesPortlet(IPortletDataProvider):
    """The Pinned pages box on the Dashboard."""

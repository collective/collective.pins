"""Install / uninstall handlers."""

from collective.pins.pins import remove_box_from_dashboards
from plone.base.interfaces import INonInstallable
from Products.CMFCore.utils import getToolByName
from zope.interface import implementer

import logging


logger = logging.getLogger("collective.pins")


@implementer(INonInstallable)
class HiddenProfiles:
    def getNonInstallableProfiles(self):
        """Keep the uninstall profile out of the add-on lists (Site Setup, new-site form)."""
        return ["collective.pins:uninstall"]


def uninstall(setup_tool):
    """Post-handler of the uninstall profile (called with portal_setup): take the box off every Dashboard."""
    removed = remove_box_from_dashboards(getToolByName(setup_tool, "portal_url").getPortalObject())
    logger.info("Removed the Pinned pages box from %d dashboard(s)", removed)

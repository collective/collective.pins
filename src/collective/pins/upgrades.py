"""Upgrade steps (Site Setup › Add-ons shows them when the profile is behind)."""

from collective.pins.pins import convert_all
from Products.CMFCore.utils import getToolByName

import logging


logger = logging.getLogger("collective.pins")


def to_1100(setup_tool):
    """1.1.0: store each pin as a record (star, pinning order, date pinned) instead of a bare UID."""
    converted = convert_all(getToolByName(setup_tool, "portal_url").getPortalObject())
    logger.info("Converted the pins of %d people to records", converted)

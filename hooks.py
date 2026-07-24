import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def post_init_hook(cr, registry=None):
    """Fetch the UTM value right after install so the currency is usable at once.

    Best effort: if the network/provider is unavailable during installation the
    update is simply skipped (the scheduled action and the manual button will
    take care of it later).
    """
    env = api.Environment(cr, SUPERUSER_ID, {})
    try:
        env["res.currency"]._l10n_cl_utm_update_rate(raise_on_error=False)
    except Exception:  # pragma: no cover - defensive, never break the install
        _logger.exception("l10n_cl_currency_utm: post-install UTM update failed.")

import json
import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

L10N_CL_UTM_API_URL_DEFAULT = "https://mindicador.cl/api/utm"


class ResCurrency(models.Model):
    _inherit = "res.currency"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @api.model
    def _l10n_cl_utm_get_currency(self):
        """Return the UTM currency recordset (by xml id, fallback to its code)."""
        currency = self.env.ref(
            "l10n_cl_currency_utm.currency_utm", raise_if_not_found=False
        )
        if currency and currency.exists():
            return currency
        return self.search([("name", "=", "UTM")], limit=1)

    def _l10n_cl_utm_get_api_url(self):
        self.ensure_one()
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("l10n_cl_currency_utm.api_url")
            or L10N_CL_UTM_API_URL_DEFAULT
        )

    # ------------------------------------------------------------------
    # Provider: mindicador.cl
    # ------------------------------------------------------------------
    @api.model
    def _l10n_cl_utm_fetch_value(self):
        """Fetch the latest UTM value (in CLP) and its date from mindicador.cl.

        mindicador.cl ``/api/utm`` returns::

            {
              "codigo": "utm",
              "nombre": "Unidad Tributaria Mensual (UTM)",
              "serie": [
                {"fecha": "2026-07-01T04:00:00.000Z", "valor": 71649},
                ...
              ]
            }

        ``serie`` is ordered descending by date; we still pick the newest entry
        explicitly to be safe.
        """
        url = self._l10n_cl_utm_get_api_url()
        try:
            import urllib.request

            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Odoo l10n_cl_currency_utm"},
            )
            with urllib.request.urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise UserError(
                _(
                    "Could not fetch the UTM value from %(url)s.\n%(error)s",
                    url=url,
                    error=exc,
                )
            ) from exc
        serie = payload.get("serie") if isinstance(payload, dict) else None
        if not serie:
            raise UserError(
                _("Unexpected response from %(url)s (no 'serie' key).", url=url)
            )
        latest = max(serie, key=lambda item: item.get("fecha", ""))
        value = latest.get("valor")
        fecha = latest.get("fecha")
        if value is None or not fecha:
            raise UserError(
                _("Unexpected response from %(url)s (missing value or date).", url=url)
            )
        try:
            return {"value": float(value), "date": fields.Date.to_date(fecha[:10])}
        except (TypeError, ValueError) as exc:
            raise UserError(
                _(
                    "Unexpected response from %(url)s (invalid value/date format).",
                    url=url,
                )
            ) from exc

    # ------------------------------------------------------------------
    # Rate update
    # ------------------------------------------------------------------
    @api.model
    def _l10n_cl_utm_update_rate(self, raise_on_error=False):
        """Fetch the latest UTM value and create/update the matching rate.

        UTM is expressed in CLP. Odoo stores the rate of a currency relative to
        the company's main currency (the one whose rate is 1). When the company
        currency is CLP, the stored rate is ``1 / utm_value`` so that 1 UTM
        converts back to the right amount of CLP. If the company currency is not
        CLP, the value is meaningless and a warning is logged.
        """
        currency = self._l10n_cl_utm_get_currency()
        if not currency:
            _logger.warning(
                "l10n_cl_currency_utm: UTM currency not found; rate not updated."
            )
            return False

        company_currency = self.env.company.currency_id
        if company_currency.name != "CLP":
            _logger.warning(
                "l10n_cl_currency_utm: company currency is %s, not CLP. The UTM value "
                "(published in CLP) will not be meaningful until CLP is the company currency.",
                company_currency.name,
            )

        try:
            data = self._l10n_cl_utm_fetch_value()
        except Exception:
            _logger.exception(
                "l10n_cl_currency_utm: error while fetching the UTM value."
            )
            if raise_on_error:
                raise
            return False

        rate_value = 1.0 / data["value"]
        rate_date = data["date"]
        existing = self.env["res.currency.rate"].search(
            [
                ("currency_id", "=", currency.id),
                ("name", "=", rate_date),
                ("company_id", "=", False),
            ],
            limit=1,
        )
        if existing:
            existing.sudo().write({"rate": rate_value})
        else:
            self.env["res.currency.rate"].sudo().create(
                {
                    "currency_id": currency.id,
                    "name": rate_date,
                    "rate": rate_value,
                    "company_id": False,
                }
            )
        _logger.info(
            "l10n_cl_currency_utm: UTM rate updated for %s (1 UTM = %.2f CLP).",
            rate_date,
            data["value"],
        )
        return True

    def action_l10n_cl_utm_update_rate(self):
        """Manual 'Update UTM Rate' button shown on the UTM currency form."""
        self.ensure_one()
        self._l10n_cl_utm_update_rate(raise_on_error=True)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("UTM rate"),
                "message": _("The UTM rate has been updated."),
                "type": "success",
                "sticky": False,
            },
        }

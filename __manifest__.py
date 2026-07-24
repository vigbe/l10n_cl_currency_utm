{
    "name": "Chile - UTM Currency",
    "version": "18.0.1.0.0",
    "summary": "UTM (Unidad Tributaria Mensual) as a currency for the Chilean localization",
    "description": """
Chile - UTM Currency
====================

Registers the UTM (Unidad Tributaria Mensual) as an Odoo currency so it can be
used in the Chilean localization, and keeps its monthly value (in CLP) up to
date from the public mindicador.cl API.

Highlights
----------
* Creates the UTM currency (res.currency).
* Scheduled action keeps the UTM/CLP rate up to date (mindicador.cl).
* Manual "Update UTM Rate" button on the currency form.

The company currency is expected to be CLP (Chilean Peso), which is the rate-1
reference currency. See README.md for the rate convention and configuration.
""",
    "author": "vicbas",
    "website": "https://github.com/vicbas/l10n_cl_currency_utm",
    "license": "LGPL-3",
    "category": "Localization",
    "depends": [
        "base",
    ],
    "data": [
        "data/res_currency_data.xml",
        "data/ir_cron_data.xml",
        "views/res_currency_views.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
    "auto_install": False,
}

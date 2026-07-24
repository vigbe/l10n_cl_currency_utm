# l10n_cl_currency_utm

**Chile — UTM as an Odoo currency**

Registers the **UTM (Unidad Tributaria Mensual)** as a real `res.currency` so it
can be selected and used in the Chilean localization, and keeps its monthly value
(in CLP) up to date automatically from the public [mindicador.cl](https://mindicador.cl)
API.

Available branches:

| Branch  | Odoo |
| ------- | ---- |
| `main`  | 19   |
| `18.0`  | 18   |
| `17.0`  | 17   |
| `16.0`  | 16   |

## What it does

1. **Creates the `UTM` currency** (`res.currency`) on install — code `UTM`,
   symbol `UTM`, two decimal places.
2. **Updates the UTM/CLP rate automatically** via a scheduled action that calls
   `https://mindicador.cl/api/utm` and stores a `res.currency.rate` (one per
   month, dated on the first day).
3. **Manual "Update UTM Rate" button** on the currency form (only visible for
   the UTM currency).
4. **Post-install fetch**: the current UTM value is fetched right after install
   so the currency is usable immediately (best effort — skipped if the network
   is unavailable during installation).

## The rate convention (important)

UTM is published **in CLP** (e.g. `1 UTM = 71 649 CLP`).

Odoo stores the rate of a currency relative to the company's main currency — the
one whose rate is `1`. For a Chilean company the main currency is **CLP**, so the
stored rate is:

```
rate = 1 / utm_value_in_clp
```

This is the same convention every currency module uses against a low-value base
currency. Example: with `1 UTM = 71 649 CLP`, the stored `rate` is
`1 / 71649 ≈ 1.3957e-5`, and converting `1 UTM → CLP` correctly yields `71649`.

> Requires the **company currency to be CLP**. If it is not, the UTM value
> (published in CLP) is meaningless and a warning is logged on each update.

The `res.currency.rate.rate` field uses `digits=0` (PostgreSQL double precision)
in Odoo 16–19, so the tiny rate is stored without precision loss. The historical
precision problem of old community modules (Odoo 8, `digits=(12,6)`) no longer
exists.

## Installation

1. Put the module in your addons path (or clone the matching branch).
2. Update the apps list.
3. Install **Chile - UTM Currency** (`l10n_cl_currency_utm`).
4. Make sure your company currency is **CLP** (Chilean localization).

## Configuration

The data source URL is stored in a system parameter and can be changed without
code:

`Settings → Technical → Parameters → System Parameters → l10n_cl_currency_utm.api_url`

Default: `https://mindicador.cl/api/utm`

The scheduled action (`Settings → Technical → Actions → Scheduled Actions →
Chile: Update UTM currency rate`) runs daily. The UTM value changes monthly, so
you may safely change the interval to weekly/monthly if you prefer.

## How UTM values are sourced

`GET https://mindicador.cl/api/utm` returns:

```json
{
  "codigo": "utm",
  "nombre": "Unidad Tributaria Mensual (UTM)",
  "serie": [
    {"fecha": "2026-07-01T04:00:00.000Z", "valor": 71649},
    {"fecha": "2026-06-01T04:00:00.000Z", "valor": 71506}
  ]
}
```

The newest entry in `serie` is used: `valor` is the UTM value in CLP and `fecha`
(1st of the month) is the rate date.

## Version notes

- **17 / 18 / 19**: use the modern view syntax (`invisible="..."` expression form).
- **16**: the only view difference is `attrs="{'invisible': [('name', '!=', 'UTM')]}"`
  on the manual button (Odoo 16 predates the expression-based `invisible`).

## License

LGPL-3

## Author

vicbas

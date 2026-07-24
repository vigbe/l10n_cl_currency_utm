# Odoo loads the module package, its models (side-effect registration) and the
# post-install hook from this file. Re-export them so static checkers treat the
# imports as used.
from . import models
from .hooks import post_init_hook

__all__ = ["models", "post_init_hook"]

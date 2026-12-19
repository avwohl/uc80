"""Z80 settings for the shared dead store pass."""

import os
from uc_core.deadstore import run


class DeadStoreMixin:
    enable_dead_store = True

    def _dse_run(self, unit):
        if not self.enable_dead_store or os.environ.get("UC80_NO_DSE"):
            return {}
        only = os.environ.get("UC80_DSE_ONLY")
        return run(unit, vol=self._vol, skip=self.optnone | set(getattr(self, "naked", ())),
                   only=set(only.split(",")) if only else None,
                   debug=bool(os.environ.get("UC80_DSE_DEBUG")),
                   overwrite=not os.environ.get("UC80_NO_DSE_OVERWRITE"))

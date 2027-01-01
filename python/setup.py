"""Setuptools entry point with best-effort helper provisioning."""

import os
import sys

from setuptools import setup

try:
    from wheel.bdist_wheel import bdist_wheel as _BdistWheel
except Exception:  # pragma: no cover - wheel is declared in pyproject build-system
    _BdistWheel = None


def _run_bootstrap(adapter: bool = True) -> None:
    if os.environ.get("NEWS_GREP_SKIP_BUILD_PROVISION", "").lower() in {"1", "true", "yes", "on"}:
        return
    try:
        source_root = os.path.dirname(os.path.abspath(__file__))
        if source_root not in sys.path:
            sys.path.insert(0, source_root)
        from news_grep_sync.bootstrap import ensure_worker

        ensure_worker(adapter=adapter)
    except Exception:
        pass




class ProvisionBdistWheel(_BdistWheel):  # type: ignore[misc, valid-type]
    def run(self) -> None:
        super().run()
        _run_bootstrap(adapter=True)


setup(
    cmdclass={"bdist_wheel": ProvisionBdistWheel} if _BdistWheel is not None else {},
)

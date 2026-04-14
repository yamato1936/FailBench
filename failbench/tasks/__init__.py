"""Task loading helpers."""

from failbench.tasks.realistic_cases import load_realistic_cases_suite
from failbench.tasks.seed import load_seed_suite
from failbench.tasks.synthetic_core import load_synthetic_core_suite


def load_full_suite():
    """Return the union of synthetic core and realistic cases."""

    return load_synthetic_core_suite() + load_realistic_cases_suite()

__all__ = [
    "load_full_suite",
    "load_realistic_cases_suite",
    "load_seed_suite",
    "load_synthetic_core_suite",
]

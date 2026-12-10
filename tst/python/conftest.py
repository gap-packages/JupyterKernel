"""Pytest setup for the GAP Jupyter kernel test suite.

Verify that tests use the current launcher and signal interrupts.
"""

from pathlib import Path

import pytest
from jupyter_client.kernelspec import KernelSpecManager, NoSuchKernel


KERNEL_NAME = "gap-4"


def pytest_configure(config):
    repair = (
        "From the package directory, using the same Python as pytest, run:\n"
        "    python -m pip install '.[test]'\n"
        "    python -m jupyter_client.kernelspecapp install --user --replace "
        "etc/jupyter --name gap-4\n"
    )
    try:
        spec = KernelSpecManager().get_kernel_spec(KERNEL_NAME)
    except NoSuchKernel:
        pytest.exit(
            f"kernel {KERNEL_NAME!r} is not registered with Jupyter.\n"
            + repair,
            returncode=2,
        )
    if (spec.interrupt_mode != "signal"
            or (spec.argv and Path(spec.argv[0]).name == "jupyter-kernel-gap")):
        pytest.exit(
            f"kernel {KERNEL_NAME!r} uses an outdated kernelspec at {spec.resource_dir}.\n"
            f"argv: {spec.argv!r}; interrupt_mode: {spec.interrupt_mode!r}.\n"
            "An older user kernelspec can shadow the one installed by pip.\n"
            + repair,
            returncode=2,
        )

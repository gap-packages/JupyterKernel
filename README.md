[![CI](https://github.com/gap-packages/JupyterKernel/actions/workflows/CI.yml/badge.svg?branch=master)](https://github.com/gap-packages/JupyterKernel/actions?query=workflow%3ACI+branch%3Amaster)
[![Code Coverage](https://codecov.io/github/gap-packages/JupyterKernel/coverage.svg?branch=master&token=)](https://codecov.io/gh/gap-packages/JupyterKernel)
[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/gap-packages/JupyterKernel/HEAD)
# The JupyterKernel GAP package 

This package implements the [Jupyter](https://www.jupyter.org) protocol in GAP.

## Installation

The supported frontend environment is Jupyter Notebook 7 / JupyterLab 4
with Python 3.8+ on Linux and macOS. Classic Notebook (5/6) is no longer
supported.

### Dependencies

JupyterKernel itself does not need compilation, but it depends on several
other GAP packages that do. On Debian/Ubuntu the system-level prerequisites
are:

- `libzmq3-dev`
- `m4`

Requires GAP 4.12 or later and json 2.4.0 or later. Update json separately
if your GAP distribution bundles an older version. The other required GAP
packages are listed in `PackageInfo.g` (`io`, `uuid`, `ZeroMQInterface`,
`crypting`, `GAPDoc`).

### Installing the kernel

#### Quick start (no Jupyter installed)

From the package directory:

    ./start-jupyter.sh

That creates a venv under `~/.cache/gap-jupyter/venv`, installs the
kernel + JupyterLab into it, then opens a JupyterLab session.
Subsequent runs reuse the venv. Requires Python 3.8+.
The kernel auto-discovers GAP via `JUPYTER_GAP_EXECUTABLE`, `$PATH`,
or the conventional `<gap-root>/gap` next to the `pkg/`
directory — in that order.

#### Adding the kernel to your existing Jupyter

From the package directory:

    pip install .

That single command:

- installs the `gap_jupyter_kernel` Python launcher,
- registers the kernel spec under `share/jupyter/kernels/gap-4`,
- registers the bundled JupyterLab extension under
  `share/jupyter/labextensions/jupyterlab-gap-mode` for syntax
  highlighting.

JupyterLab and Notebook 7 discover both at startup; `GAP 4` shows up in
the kernel selector and GAP cells get highlighted automatically.

No Node.js or npm is needed.

If GAP is not on your `PATH`, set `JUPYTER_GAP_EXECUTABLE` to the absolute
path of the `gap` binary; the launcher reads it on every start.

#### Upgrading an existing installation

An old user-installed `gap-4` kernelspec can shadow the new one installed
by pip. From this package directory, replace it using the same Python
environment as Jupyter:

    python -m pip install .
    python -m jupyter_client.kernelspecapp install --user --replace etc/jupyter --name gap-4

The current kernelspec runs `python -m gap_jupyter_kernel` and uses signal
interrupts. The old `jupyter-kernel-gap` launcher bypasses the heartbeat
helper, and its message-based interrupts leave running computations stuck.

### Running

    jupyter notebook
    # or
    jupyter lab

then pick `GAP 4` as the kernel.

### JupyterHub

JupyterHub starts an ordinary Jupyter server for each user, so it does not
need a separate GAP integration. Install the `gap-jupyter` wheel in the
Python environment used by `jupyterhub-singleuser`, or in a shared Jupyter
prefix visible to those environments. GAP must also be available to each
single-user server through `PATH` or `JUPYTER_GAP_EXECUTABLE`.

For container-based deployments, install both GAP and the wheel in the
single-user image. See JupyterHub's
[user environment documentation](https://jupyterhub.readthedocs.io/en/stable/howto/configuration/config-user-env.html)
for the available shared and per-environment installation models.

### Windows (experimental)

GAP's Windows distribution runs inside Cygwin. The kernel has been tested
with Cygwin Python as a Jupyter client, including real protocol tests,
interrupts, and execution of the demo notebooks through `nbconvert`.

The full JupyterLab / Jupyter Server stack is not currently supported inside
Cygwin, because some of its Python dependencies do not build there. In
particular, `start-jupyter.sh` is not a supported Windows installation path.
This experimental support is useful for testing the GAP kernel from Cygwin,
but it is not yet an end-user JupyterLab installation for Windows.

### Syntax highlighting

GAP cells are highlighted by a CodeMirror 6 mode shipped as a prebuilt
JupyterLab extension (`jupyterlab-gap-mode`). It is installed automatically
by `pip install .` and discovered by JupyterLab and Notebook 7 without any
extra step. Verify with:

    jupyter labextension list

The mode tokenises GAP keywords (`function`/`end`, `if`/`fi`, `for`/`od`
…), comments (`#`-to-end-of-line), strings, character literals, numbers,
and the standard operators (`:=`, `..`, `->`, `<>`).

#### Rebuilding the extension (contributors only)

The built extension in `gap_jupyter_kernel/labextension/` is committed, so
installing needs neither Node.js nor npm. Its source is in `src/` and
`style/`; after changing either, rebuild with Node.js 18+ and commit the
result (CI fails if the committed copy is stale):

    pip install 'jupyterlab>=4.5,<4.6'
    npm ci
    npm run build:prod

When bumping `PackageInfo.g`, update the npm package and bundled extension
versions too. CI checks them with `python dev/check-versions.py`.

### Interrupting a running computation

The notebook's interrupt button sends SIGINT directly to the GAP process
(`interrupt_mode: "signal"` in `kernel.json`). GAP's own interrupt handler
turns that into a normal "user interrupt" error, which the kernel converts
to an `execute_reply` with `status: "error"` and `ename: "KeyboardInterrupt"`.

Caveat: GAP only checks for an interrupt at GAP-level statement boundaries.
Tight C-level loops — e.g. some `Factors(BigInteger)` calls — will not be
interruptible until they return to the interpreter.

A Python helper keeps heartbeat replies available during computations and
exits automatically with GAP. Control requests such as shutdown still wait
for the running computation; use the interrupt button to stop it first.

### Troubleshooting

The kernel reports startup problems in the terminal running Jupyter. To
check that the package loads in plain GAP:

    gap -q -c 'Print(LoadPackage("JupyterKernel", ">= 2.0"), "\n"); QUIT;'

If that prints `fail`, run `SetInfoLevel(InfoPackageLoading, 4);
LoadPackage("JupyterKernel");` in GAP to see which dependency is missing.

## Running the tests

In a Python virtual environment, from the package directory:

    python -m pip install '.[test]'
    python -m pytest tst/python/ -v

The `[test]` extra installs `jupyter_kernel_test` and pytest. GAP must be
able to load this checkout and its compiled dependencies. Set
`JUPYTER_GAP_EXECUTABLE` to select a particular GAP binary. The GAP-side
tests can also be run with `gap -q -T tst/testinstall.g`.

## Documentation

Information and documentation can be found in the manual, available
as PDF `doc/manual.pdf` or as HTML `doc/chap0_mj.html`, or on the package
homepage at

  <https://gap-packages.github.io/JupyterKernel/>

## Bug reports and feature requests

Please submit bug reports and feature requests via our GitHub issue tracker:

  <https://github.com/gap-packages/JupyterKernel/issues>


# License

JupyterKernel is free software; you can redistribute it and/or modify it under
the terms of the BSD 3-clause license.

For details see the files COPYRIGHT.md and LICENSE.

# Acknowledgement

<table class="none">
<tr>
<td>
  <img src="https://opendreamkit.org/public/logos/Flag_of_Europe.svg" width="128">
</td>
<td>
  This infrastructure is part of a project that has received funding from the
  European Union's Horizon 2020 research and innovation programme under grant
  agreement No 676541.
</td>
</tr>
</table>

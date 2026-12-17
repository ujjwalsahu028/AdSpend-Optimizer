"""Run twice in independent Python kernels and retain verified outputs."""

import os
import sys
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient
from ipykernel.kernelspec import install

from src.config import ROOT


def execute(path):
    book = nbformat.read(path, as_version=4)
    client = NotebookClient(
        book, timeout=180, kernel_name="python3", record_timing=False
    )
    client.execute(cwd=str(path.parent))
    nbformat.validate(book)
    return book


def outputs(book):
    return [cell.outputs for cell in book.cells if cell.cell_type == "code"]


if __name__ == "__main__":
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError("Select Python 3.12")
    paths = sorted((ROOT / "notebooks").glob("0[123]_*.ipynb"))
    assert len(paths) == 3
    with TemporaryDirectory() as prefix:
        install(prefix=prefix, kernel_name="python3")
        os.environ["JUPYTER_PATH"] = os.path.join(prefix, "share", "jupyter")
        os.environ["MPLBACKEND"] = "module://matplotlib_inline.backend_inline"
        for path in paths:
            first = execute(path)
            second = execute(path)
            assert outputs(first) == outputs(second), path
            nbformat.write(second, path)
            print(path.name, len(second.cells), "cells, identical outputs", flush=True)

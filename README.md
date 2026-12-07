# DSMS Docs

This repository hosts the Sphinx user documentation for the DSMS.

The full documentation is available at [https://dsms.readthedocs.io/](https://dsms.readthedocs.io/).

## Local rendering

### HTML

`sphinx-autobuild` builds the docs, serves them at http://localhost:8000 and rebuilds them when a source file changes.

With Docker:

```shell
docker build -f local_build.Dockerfile -t dsms-docs .
docker run --rm -v $PWD:/app -p 8000:8000 dsms-docs
```

Or in a virtual environment with Python 3.11 or newer:

```shell
pip install .
sphinx-autobuild docs docs/_build/html
```

The build on Read the Docs fails on warnings, so check that your local build has none.

### PDF (LaTeX)

With a LaTeX installation (`latexmk`), from the root of the repository:

```shell
pip install .
make -C docs latexpdf
```

The PDF is written to `docs/_build/latex/DSMS_user_docs.pdf`.

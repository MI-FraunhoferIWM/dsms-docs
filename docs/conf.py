# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
#
# import os
# import sys
# sys.path.insert(0, os.path.abspath('.'))

# -- Project information -----------------------------------------------------

project = "DSMS"
copyright = "2024, Materials Informatics Team at Fraunhofer IWM"
author = "Pablo de Andres (Fraunhofer IWM)"

# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    "myst_parser",  # markdown source support
    "sphinx_copybutton",  # Copy button for codeblocks
    "sphinx.ext.autosectionlabel",  # Auto-generate section labels.
    "sphinx_design",  # Create panels in a grid layout or as drop-downs
]

# Section labels are prefixed with their document, so equal headings on
# different pages do not clash.
autosectionlabel_prefix_document = True

myst_enable_extensions = [
    "colon_fence",
    "smartquotes",
    "strikethrough",
    "replacements",
]

# Anchors for headings, so links such as page.md#section work.
myst_heading_anchors = 3

master_doc = "index"

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Options for HTML output -------------------------------------------------


html_theme = "sphinx_book_theme"
html_logo = "assets/img/logo.png"
html_favicon = "assets/img/favicon.png"


html_static_path = ["assets"]

# -- Options for LaTeX output -------------------------------------------------
latex_documents = [
    (
        "index",
        "DSMS_user_docs.tex",
        "DSMS user docs",
        "Materials Informatics team at Fraunhofer IWM",
        "manual",
        "false",
    )
]
latex_logo = "assets/img/logo.png"
latex_elements = {"figure_align": "H"}

suppress_warnings = ["myst.mathjax"]

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# elanmanweb documentation build configuration file, created by
# sphinx-quickstart on Thu Nov 30 12:32:09 2017.
#
import os
import sys
import django

sys.path.insert(0, os.path.abspath('..'))

os.environ['DJANGO_SETTINGS_MODULE'] = 'elanmanweb.docsettings'

django.setup()

extensions = ['sphinx.ext.autodoc',
              'sphinx.ext.doctest',
              'sphinx.ext.intersphinx',
              'sphinx.ext.todo',
              'sphinx.ext.coverage',
              'sphinx.ext.imgmath',
              'sphinx.ext.githubpages']

templates_path = ['_templates']

source_suffix = '.rst'

master_doc = 'index'

project = 'elanmanweb'
copyright = '2017, Ilan Harel'
author = 'Ilan Harel'

version = '0.1'
release = '0.1'

language = 'en'

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

pygments_style = 'sphinx'

# todo_include_todos = True
html_theme = 'sphinx_rtd_theme'
html_logo = 'img/logo.png'
html_theme_options = {
    'logo_only': True,
    'version_selector': False,
}

htmlhelp_basename = 'elanmanwebdoc'

intersphinx_mapping = {'python': ('https://docs.python.org/3', None)}

autodoc_member_order = 'bysource'
autodoc_default_options = {'members': True, 'undoc-members': True, 'show-inheritance': True}
autosummary_generate = True
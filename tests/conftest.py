import os
import sys

# Ensure tests can import the mock xbmc modules
sys.path.insert(0, os.path.dirname(__file__))
# Ensure tests can import the addon modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog'))

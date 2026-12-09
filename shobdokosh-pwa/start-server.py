#!/usr/bin/env python3
"""পুরনো নামের সংগে সামঞ্জস্য — INSTALL-ME.py চালায়।"""
import runpy, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
runpy.run_path('INSTALL-ME.py', run_name='__main__')

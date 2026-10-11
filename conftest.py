"""
conftest.py — ensures that the butterfly_effect_game package root is on sys.path
for all test files, so imports like `from model.island_model import ...` work.
"""
import sys
import os

# Add the game package root to sys.path
sys.path.insert(0, os.path.dirname(__file__))

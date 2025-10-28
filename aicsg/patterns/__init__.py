"""Vulnerability pattern management."""

from .database import PatternDatabase
from .loader import PatternLoader
from .matcher import PatternMatcher

__all__ = ["PatternDatabase", "PatternLoader", "PatternMatcher"]

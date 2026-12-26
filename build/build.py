#!/usr/bin/env python3
"""Publie le site MemorIA GCP avec moteur-publication. Réglages : content/site.yml.

Usage : python3 build/build.py
"""

from pathlib import Path

from moteur_publication import publier

publier(Path(__file__).resolve().parent.parent)

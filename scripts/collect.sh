#!/bin/bash
# scripts/collect.sh
cd "/Users/adrian/Documents/dev/content factory/content source"
source .venv/bin/activate 2>/dev/null || true
python -m app collect >> data/collect.log 2>&1

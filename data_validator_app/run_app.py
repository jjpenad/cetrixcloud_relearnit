#!/usr/bin/env python3
"""
Launcher script for Data Validator Application.
Run this script to start the application.
"""

import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

from main import main

if __name__ == "__main__":
    main()


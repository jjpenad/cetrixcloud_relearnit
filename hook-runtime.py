"""
Runtime hook for PyInstaller to set up module paths correctly.
This file is automatically executed when the exe starts.
"""

import sys
import os
from pathlib import Path

# When running as a PyInstaller bundle, sys._MEIPASS contains the path to the temporary folder
# where PyInstaller extracts the bundled files
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    if hasattr(sys, '_MEIPASS'):
        # Add the temporary extraction directory to the path
        base_path = Path(sys._MEIPASS)
        # The modules should be in the base_path
        sys.path.insert(0, str(base_path))
        
        # Also try to add the parent directory structure if needed
        # This mimics the behavior of the original code
        app_dir = base_path / 'data_validator_app'
        if app_dir.exists():
            sys.path.insert(0, str(base_path))


# Building the Data Validator Application Executable

This guide will help you create a standalone `.exe` file for the Data Validator Application.

## Prerequisites

1. **Python 3.8+** installed on your system
2. **All dependencies installed** in your virtual environment
3. **PyInstaller** installed

## Step 1: Install PyInstaller

Open a terminal/command prompt in the project root directory and activate your virtual environment, then install PyInstaller:

```bash
# Activate your virtual environment first
# For Windows PowerShell:
.\data_validator_app\venv\Scripts\Activate.ps1

# Or for Command Prompt:
data_validator_app\venv\Scripts\activate.bat

# Install PyInstaller
pip install pyinstaller
```

## Step 2: Build the Executable

Run PyInstaller with the spec file:

```bash
pyinstaller build_exe.spec
```

This will:
- Create a `build` folder with temporary files
- Create a `dist` folder containing the `DataValidatorApp.exe` file

## Step 3: Test the Executable

1. Navigate to the `dist` folder
2. Run `DataValidatorApp.exe` to test it
3. The executable should work independently without Python installed

## Step 4: Distribution

The entire `dist/DataValidatorApp` folder (or just the `.exe` if using one-file mode) can be distributed to other Windows machines. The executable is self-contained and includes all necessary dependencies.

## Troubleshooting

### Issue: "Module not found" errors (e.g., "No module named 'mvc'")

If you encounter missing module errors:
1. **Check the spec file**: Make sure `build_exe.spec` includes all necessary modules in `hiddenimports`
2. **Verify paths**: Ensure `pathex` in the spec file includes the project root and app directory
3. **Rebuild**: Delete the `build` and `dist` folders, then rebuild:
   ```bash
   rmdir /s /q build dist
   pyinstaller build_exe.spec
   ```
4. **Check runtime hook**: The `hook-runtime.py` file should be in the project root and included in the spec file

### Issue: "ModuleNotFoundError: No module named 'mvc'"

This specific error means PyInstaller isn't finding your application modules. The updated spec file should fix this by:
- Adding all modules to `hiddenimports`
- Setting correct `pathex` values
- Including a runtime hook to set up paths correctly

If the error persists:
1. Try building with console enabled temporarily to see full error messages:
   - In `build_exe.spec`, change `console=False` to `console=True`
   - Rebuild and run to see the full traceback
2. Verify all `__init__.py` files exist in your module directories
3. Check that the module structure matches what's in `hiddenimports`

### Issue: Large file size

The executable will be large (100-200MB) because it includes Python, pandas, and all dependencies. This is normal.

### Issue: Antivirus warnings

Some antivirus software may flag PyInstaller executables as suspicious. This is a false positive. You may need to:
- Add an exception in your antivirus
- Sign the executable with a code signing certificate (for production)

### Issue: Console window appears

If you see a console window, set `console=False` in the `EXE()` section of the spec file (already set).

## Alternative: One-File Mode

If you want a single `.exe` file instead of a folder, modify the `EXE()` section in `build_exe.spec`:

```python
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DataValidatorApp',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)
```

Then add this after the `exe` definition:

```python
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DataValidatorApp',
)
```

## Custom Icon (Optional)

To add a custom icon:
1. Create or obtain a `.ico` file
2. Update the `icon` parameter in the `EXE()` section:
   ```python
   icon='path/to/your/icon.ico',
   ```

## Notes

- The first run of the executable may be slower as it extracts files
- Keep the `build_exe.spec` file for future rebuilds
- You can modify the spec file to customize the build process


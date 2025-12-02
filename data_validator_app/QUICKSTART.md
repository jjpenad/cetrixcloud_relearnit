# Quick Start Guide

## Installation

1. **Navigate to the application directory**:
   ```bash
   cd data_validator_app
   ```

2. **Install required packages**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

**Option 1: Run the launcher script**
```bash
python run_app.py
```

**Option 2: Run main directly**
```bash
python main.py
```

## Using the Terms Section

1. **Start the application** - The Terms section is shown by default

2. **Upload your file**:
   - Click "Browse Files"
   - Select a CSV or Excel file with Terms data
   - Supported formats: `.csv`, `.xlsx`, `.xls`

3. **Validate the data**:
   - Click "Validate Data" button
   - Review errors in the "Errors" tab
   - Review warnings in the "Warnings" tab

4. **Fix any errors** (if needed):
   - Update your source file
   - Re-upload and re-validate

5. **Generate output**:
   - Click "Generate Output CSV"
   - Choose where to save the file
   - The output includes all data with validation status

## Sample Terms File

Create a CSV file with this structure:

```csv
Term Name,Term Number,Week,Season,Term Year,Start Date,End Date
Fall 2024,Term 1,12,Fall,2024,01/09/2024,15/12/2024
Spring 2025,Term 2,12,Spring,2025,01/01/2025,15/04/2025
```

## Required Columns

- **Term Name** (mandatory)
- **Term Number** (mandatory: "Term 1" or "Term 2")
- **Week** (mandatory: positive integer)

## Optional Columns

- Term Code
- Is Default Term
- Term Year
- Season (Spring, Winter, Fall, Summer)
- Term Order
- Start Date (dd/mm/yyyy)
- End Date (dd/mm/yyyy)

## Troubleshooting

**Application won't start:**
- Make sure Python 3.7+ is installed
- Install dependencies: `pip install -r requirements.txt`

**File won't upload:**
- Check file format (CSV or Excel only)
- Ensure file is not corrupted

**Validation errors:**
- Check that required columns are present
- Verify date format is dd/mm/yyyy
- Ensure Term Number is exactly "Term 1" or "Term 2"
- Check that dates don't overlap for terms in the same year


# Data Validator Desktop Application

A Python desktop application for validating and verifying data files before importing them into systems. The application provides a step-by-step validation process for Terms, Programs, Cohorts, and Courses data.

## Features

- 📋 **Sequential Section Validation**: Complete sections in order (Terms → Programs → Cohorts → Courses)
- 📁 **File Upload Support**: Accepts both CSV and Excel files
- ✅ **Comprehensive Validation**: Validates data according to business rules
- 🚨 **Error Display**: Shows all errors and warnings before generating output
- 📊 **CSV Output**: Generates a detailed CSV file with validation results
- 🎨 **Modern UI**: Clean, user-friendly interface with sidebar navigation

## Current Implementation: Terms Section

The Terms section is fully implemented with the following features:

### Required Fields
- **Term Name** (mandatory)
- **Term Number** (mandatory: Term 1 or Term 2)
- **Week** (mandatory: must be a positive integer)

### Optional Fields
- **Term Code** (optional, warning if not provided)
- **Is Default Term** (optional)
- **Term Year** (optional)
- **Season** (optional: Spring, Winter, Fall, Summer)
- **Term Order** (optional)
- **Start Date** (optional, format: dd/mm/yyyy)
- **End Date** (optional, format: dd/mm/yyyy)

### Validation Rules

1. **Date Format**: Dates must be in `dd/mm/yyyy` format
2. **Date Range**: End Date must be after Start Date
3. **No Overlaps**: Terms in the same year cannot have overlapping date ranges
4. **Season Validation**: Must be one of: Spring, Winter, Fall, Summer
5. **Term Number**: Must be "Term 1" or "Term 2"
6. **Week**: Must be a positive integer

## Installation

1. **Install Python 3.7 or higher**

2. **Install dependencies**:
   ```bash
   cd data_validator_app
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application**:
   ```bash
   python main.py
   ```

2. **Navigate to Terms section** (default)

3. **Upload a file**:
   - Click "Browse Files"
   - Select a CSV or Excel file with Terms data

4. **Validate the data**:
   - Click "Validate Data"
   - Review errors and warnings in the tabs

5. **Generate output**:
   - Click "Generate Output CSV"
   - Choose where to save the file
   - The output CSV will include all data with validation status and error/warning messages

## File Format

Your Terms file should have the following columns (at minimum):

| Column Name | Required | Format/Options |
|------------|----------|---------------|
| Term Name | Yes | Text |
| Term Number | Yes | "Term 1" or "Term 2" |
| Week | Yes | Positive integer |
| Term Code | No | Text |
| Is Default Term | No | Yes/No, True/False, 1/0 |
| Term Year | No | Year number |
| Season | No | Spring, Winter, Fall, Summer |
| Term Order | No | Positive integer |
| Start Date | No | dd/mm/yyyy |
| End Date | No | dd/mm/yyyy |

### Example CSV:

```csv
Term Name,Term Number,Week,Season,Start Date,End Date
Fall 2024,Term 1,12,Fall,01/09/2024,15/12/2024
Spring 2025,Term 2,12,Spring,01/01/2025,15/04/2025
```

## Output Format

The generated CSV includes:
- All original columns
- **Status** column (Valid/Error)
- **Errors** column (semicolon-separated error messages)
- **Warnings** column (semicolon-separated warning messages)

## Upcoming Features

- ✅ Terms Section (Complete)
- ⏳ Programs Section (Coming soon)
- ⏳ Cohorts Section (Coming soon)
- ⏳ Courses Section (Coming soon)

## Troubleshooting

### "No module named 'pandas'"
- Install dependencies: `pip install -r requirements.txt`

### "File is empty or contains no data"
- Make sure your file has data rows (not just headers)
- Check that the file is not corrupted

### "Missing required columns"
- Ensure your file has columns: Term Name, Term Number, Week
- Column names are case-sensitive

### Date parsing errors
- Use dd/mm/yyyy format (e.g., 15/12/2024)
- Avoid using Excel date serial numbers directly

## License

This project is provided as-is for internal use.


# Application Architecture - Reusable Design

## Overview

The application has been refactored to be fully reusable across different validation sections (Terms, Programs, Cohorts, Courses, etc.). Each section can have its own column definitions and validation rules while sharing the same UI and workflow.

## Key Components

### 1. Configuration System (`config/section_config.py`)

**Purpose**: Centralized configuration for each validation section.

**Usage**:
```python
from config.section_config import get_section_config, SectionConfig

# Get configuration for a section
config = get_section_config("Terms")

# Access properties
required_cols = config.required_columns
optional_cols = config.optional_columns
all_cols = config.get_all_columns()
```

**Adding a New Section**:
```python
# In config/section_config.py
NEW_SECTION_CONFIG = SectionConfig(
    name="NewSection",
    display_name="New Section Validation",
    required_columns=['Column1', 'Column2'],
    optional_columns=['Column3', 'Column4'],
    description="Description of the section."
)

# Add to registry
SECTION_CONFIGS["NewSection"] = NEW_SECTION_CONFIG
```

### 2. Generic UI Methods

**`show_section_ui(section_name)`**: 
- Displays title and description from configuration
- Works for any section automatically

**`setup_terms_section()` / `setup_programs_section()` etc.**:
- Section-specific UI setup (upload buttons, preview, etc.)
- Can be duplicated for new sections

### 3. Column Mapping Dialog

**`show_column_mapping_dialog(file_columns, section_name)`**:
- Automatically uses section configuration
- Shows required/optional columns
- Auto-matches columns when possible
- Returns mapping dictionary

### 4. Validation System

**`get_validator_for_section(section_name)`**:
- Returns appropriate validator instance
- Easy to extend with new validators

**`validate_data()`**:
- Generic validation method
- Works with any validator
- Uses current section automatically

### 5. Validator Pattern

Each validator should follow this pattern:
```python
class MyValidator:
    REQUIRED_COLUMNS = ['Col1', 'Col2']
    OPTIONAL_COLUMNS = ['Col3', 'Col4']
    
    def validate(self, df: pd.DataFrame) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        # Returns: (validated_data, errors, warnings)
        pass
```

## Adding a New Section

### Step 1: Create Configuration
```python
# In config/section_config.py
MY_SECTION_CONFIG = SectionConfig(
    name="MySection",
    display_name="My Section Validation",
    required_columns=['Required1', 'Required2'],
    optional_columns=['Optional1'],
    description="Upload a CSV or Excel file..."
)
SECTION_CONFIGS["MySection"] = MY_SECTION_CONFIG
```

### Step 2: Create Validator
```python
# In modules/my_section_validator.py
class MySectionValidator:
    REQUIRED_COLUMNS = ['Required1', 'Required2']
    OPTIONAL_COLUMNS = ['Optional1']
    
    def validate(self, df):
        # Validation logic
        return validated_data, errors, warnings
```

### Step 3: Add to Main App
```python
# In main.py
# 1. Add to section_status dict
self.section_status = {
    ...
    "MySection": False
}

# 2. Add to sidebar sections list
sections = ["Terms", "Programs", "Cohorts", "Courses", "MySection"]

# 3. Add setup method
def setup_my_section(self):
    # Copy from setup_terms_section() and customize
    pass

# 4. Add to switch_section()
elif section == "MySection":
    self.setup_my_section()

# 5. Add to get_validator_for_section()
elif section_name == "MySection":
    return MySectionValidator()
```

## Benefits of This Architecture

1. **Reusability**: UI components work for any section
2. **Maintainability**: Column definitions in one place
3. **Extensibility**: Easy to add new sections
4. **Consistency**: Same workflow for all sections
5. **Type Safety**: Configuration ensures correct column names

## File Structure

```
data_validator_app/
├── config/
│   ├── __init__.py
│   └── section_config.py      # Section configurations
├── modules/
│   ├── __init__.py
│   ├── terms_validator.py      # Terms-specific validation
│   ├── programs_validator.py   # (To be created)
│   ├── cohorts_validator.py    # (To be created)
│   └── courses_validator.py    # (To be created)
├── utils/
│   ├── __init__.py
│   └── file_handler.py         # Generic file operations
└── main.py                      # Main application (reusable UI)
```

## Current Status

✅ **Terms Section**: Fully implemented
⏳ **Programs Section**: Configuration ready, validator needed
⏳ **Cohorts Section**: Configuration ready, validator needed
⏳ **Courses Section**: Configuration ready, validator needed


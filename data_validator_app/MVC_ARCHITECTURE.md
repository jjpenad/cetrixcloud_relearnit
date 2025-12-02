# MVC Architecture Documentation

## Overview

The application has been refactored to follow the **Model-View-Controller (MVC)** architectural pattern, providing better separation of concerns, testability, and maintainability.

## Architecture Components

### 📁 Directory Structure

```
data_validator_app/
├── mvc/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── validation_model.py      # Business logic & data
│   ├── views/
│   │   ├── __init__.py
│   │   ├── main_view.py              # UI components
│   │   └── column_mapping_dialog.py  # Dialog UI
│   └── controllers/
│       ├── __init__.py
│       └── main_controller.py       # Coordination logic
├── config/
│   └── section_config.py            # Section configurations
├── modules/
│   └── terms_validator.py            # Validation logic
├── utils/
│   └── file_handler.py               # File operations
└── main_mvc.py                        # MVC entry point
```

## Component Responsibilities

### 🎯 Model (`mvc/models/validation_model.py`)

**Responsibility**: Business logic, data management, validation rules

**What it does**:
- Manages application state (current section, uploaded files, validation results)
- Handles file reading and column mapping
- Coordinates with validators
- Tracks section completion status
- Provides data access methods

**Key Methods**:
- `read_file()` - Read files
- `apply_column_mapping()` - Map columns
- `validate_data()` - Run validation
- `can_access_section()` - Check section access rules

### 🖼️ View (`mvc/views/main_view.py`)

**Responsibility**: UI presentation, user interaction display

**What it does**:
- Creates and manages all UI components
- Displays data (preview, errors, warnings)
- Shows dialogs and messages
- Handles visual updates
- **Does NOT contain business logic**

**Key Methods**:
- `show_section_header()` - Display section title/description
- `display_preview()` - Show data preview
- `display_validation_results()` - Show errors/warnings
- `ask_open_file()` / `ask_save_file()` - File dialogs
- `show_error()` / `show_warning()` / `show_info()` - Messages

### 🎮 Controller (`mvc/controllers/main_controller.py`)

**Responsibility**: Coordinates Model and View, handles user actions

**What it does**:
- Connects View events to Model operations
- Handles user interactions (button clicks, file uploads)
- Updates View based on Model state
- Orchestrates workflow (upload → map → validate → generate)
- **Contains no business logic, no UI code**

**Key Methods**:
- `handle_section_switch()` - Switch sections
- `handle_file_upload()` - Process file upload
- `handle_validate()` - Trigger validation
- `handle_generate_csv()` - Generate output

## Data Flow

```
User Action → View → Controller → Model → Validator
                ↑                           ↓
                └────────── View ←─────────┘
```

### Example: File Upload Flow

1. **User clicks "Browse Files"** → View triggers callback
2. **Controller.handle_file_upload()** → Gets file path from View
3. **Model.read_file()** → Reads and parses file
4. **Controller** → Shows column mapping dialog
5. **Model.apply_column_mapping()** → Maps columns
6. **View.display_preview()** → Shows data to user

## Benefits of MVC

### ✅ Separation of Concerns
- **Model**: Pure business logic, no UI dependencies
- **View**: Pure presentation, no business logic
- **Controller**: Coordination only, minimal logic

### ✅ Testability
- Models can be tested without UI
- Views can be tested with mock controllers
- Controllers can be tested with mock models/views

### ✅ Maintainability
- Changes to UI don't affect business logic
- Changes to validation don't affect UI
- Easy to locate code (know where to look)

### ✅ Extensibility
- Easy to add new sections (just add to Model/Controller)
- Easy to swap UI framework (just change View)
- Easy to add new validators (just extend Model)

## Adding a New Section (MVC Way)

### Step 1: Add Configuration
```python
# In config/section_config.py
NEW_SECTION_CONFIG = SectionConfig(...)
SECTION_CONFIGS["NewSection"] = NEW_SECTION_CONFIG
```

### Step 2: Create Validator
```python
# In modules/new_section_validator.py
class NewSectionValidator:
    def validate(self, df):
        # Validation logic
        pass
```

### Step 3: Update Model
```python
# In mvc/models/validation_model.py
def _get_validator(self):
    ...
    elif self.current_section == "NewSection":
        return NewSectionValidator()
```

### Step 4: Update Controller
```python
# In mvc/controllers/main_controller.py
def setup_new_section(self):
    self.view.show_file_upload_ui()
    self.view.setup_preview_area()

def show_section(self, section_name):
    ...
    elif section_name == "NewSection":
        self.setup_new_section()
```

## Migration from Current Code

The current `main.py` can continue to work, but new development should use the MVC structure:

- **Current**: `python main.py` (monolithic)
- **MVC**: `python main_mvc.py` (MVC architecture)

Both can coexist during migration.

## Comparison: Before vs After

### Before (Monolithic)
```python
class DataValidatorApp:
    # UI code
    def setup_sidebar(self): ...
    
    # Business logic
    def validate_data(self): ...
    
    # File handling
    def upload_file(self): ...
    
    # Everything mixed together!
```

### After (MVC)
```python
# Model - Business logic only
class ValidationModel:
    def validate_data(self): ...

# View - UI only
class MainView:
    def display_preview(self): ...

# Controller - Coordination only
class MainController:
    def handle_validate(self):
        results = self.model.validate_data()
        self.view.display_results(results)
```

## Best Practices

1. **Model**: Should never import tkinter or any UI libraries
2. **View**: Should never contain business logic or validation rules
3. **Controller**: Should be thin - mostly just connecting Model and View
4. **Communication**: View → Controller → Model (one direction for actions)
5. **Updates**: Model → Controller → View (one direction for state changes)

## Testing Strategy

### Model Testing
```python
def test_validation_model():
    model = ValidationModel()
    model.set_current_section("Terms")
    df = pd.DataFrame(...)
    results = model.validate_data(df)
    assert len(results[1]) == 0  # No errors
```

### View Testing
```python
def test_main_view():
    root = tk.Tk()
    view = MainView(root)
    view.display_preview(test_df)
    assert view.preview_tree.get_children()  # Has items
```

### Controller Testing
```python
def test_main_controller():
    controller = MainController(mock_root)
    controller.handle_file_upload()
    assert controller.model.uploaded_df is not None
```


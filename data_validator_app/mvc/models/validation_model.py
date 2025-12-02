"""
Model: Handles data, validation logic, and business rules.
"""

import pandas as pd
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from utils.file_handler import FileHandler
from config.section_config import get_section_config
from modules.terms_validator import TermsValidator
from modules.programs_validator import ProgramsValidator
from modules.cohorts_validator import CohortsValidator
from modules.courses_validator import CoursesValidator
from modules.student_data_validator import StudentDataValidator
from modules.course_registration_validator import CourseRegistrationValidator


class ValidationModel:
    """Model for validation operations."""
    
    def __init__(self):
        self.current_section = "Terms"
        self.uploaded_file_path = None
        self.uploaded_df = None
        self.column_mapping = None
        self.validation_results = None
        self.section_status = {
            "Terms": False,
            "Programs": False,
            "Cohorts": False,
            "Courses": False,
            "Student Data": False,
            "Course Registration Data": False
        }
        # Store completed section data for use in subsequent validations
        self.completed_section_data = {
            "Terms": None,      # DataFrame with validated Terms
            "Programs": None,   # DataFrame with validated Programs
            "Cohorts": None,    # DataFrame with validated Cohorts
            "Courses": None,    # DataFrame with validated Courses
            "Student Data": None,  # DataFrame with validated Student Data
            "Course Registration Data": None  # DataFrame with validated Course Registration Data
        }
        # Store current session data per section (for preview restoration)
        self.section_session_data = {
            "Terms": None,      # Current uploaded_df for Terms
            "Programs": None,  # Current uploaded_df for Programs
            "Cohorts": None,   # Current uploaded_df for Cohorts
            "Courses": None,    # Current uploaded_df for Courses
            "Student Data": None,  # Current uploaded_df for Student Data
            "Course Registration Data": None  # Current uploaded_df for Course Registration Data
        }
        self.section_file_paths = {
            "Terms": None,
            "Programs": None,
            "Cohorts": None,
            "Courses": None,
            "Student Data": None,
            "Course Registration Data": None
        }
        self.section_validation_results = {
            "Terms": None,
            "Programs": None,
            "Cohorts": None,
            "Courses": None,
            "Student Data": None,
            "Course Registration Data": None
        }
    
    def set_current_section(self, section_name: str):
        """
        Set the current active section.
        Saves current section data before switching.
        """
        # Save current section's data before switching
        if self.current_section and self.uploaded_df is not None:
            self.section_session_data[self.current_section] = self.uploaded_df.copy()
            self.section_file_paths[self.current_section] = self.uploaded_file_path
            self.section_validation_results[self.current_section] = self.validation_results
        
        # Switch to new section
        self.current_section = section_name
        
        # Restore new section's data
        if self.section_session_data[section_name] is not None:
            self.uploaded_df = self.section_session_data[section_name].copy()
            self.uploaded_file_path = self.section_file_paths[section_name]
            self.validation_results = self.section_validation_results[section_name]
        else:
            # No data for this section, clear current data
            self.uploaded_df = None
            self.uploaded_file_path = None
            self.validation_results = None
            self.column_mapping = None
    
    def get_section_config(self):
        """Get configuration for current section."""
        return get_section_config(self.current_section)
    
    def read_file(self, file_path: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
        """
        Read a file.
        
        Returns:
            Tuple of (DataFrame, error_message)
        """
        return FileHandler.read_file(file_path)
    
    def apply_column_mapping(self, df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
        """
        Apply column mapping to dataframe.
        
        Args:
            df: Original dataframe
            mapping: Dictionary mapping standard column names to file column names
            
        Returns:
            Dataframe with standard column names (only mapped columns)
        """
        df_mapped = df.copy()
        
        # Only keep columns that are mapped
        mapped_file_cols = list(mapping.values())
        df_mapped = df_mapped[[col for col in df_mapped.columns if col in mapped_file_cols]]
        
        # Rename columns according to mapping
        rename_dict = {file_col: std_col for std_col, file_col in mapping.items()}
        df_mapped = df_mapped.rename(columns=rename_dict)
        
        return df_mapped
    
    def validate_data(self, df: pd.DataFrame) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Validate data using appropriate validator.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Tuple of (validated_data, errors, warnings)
        """
        validator = self._get_validator()
        if not validator:
            raise ValueError(f"No validator available for {self.current_section} section.")
        
        # Pass completed section data to validator for cross-section validation
        completed_data = self.get_all_completed_data()
        
        # Check if validator supports cross-section validation
        if hasattr(validator, 'validate_with_context'):
            return validator.validate_with_context(df, completed_data)
        elif hasattr(validator, 'set_completed_data'):
            # Alternative: set completed data as attribute
            validator.set_completed_data(completed_data)
            return validator.validate(df)
        else:
            return validator.validate(df)
    
    def _get_validator(self):
        """Get validator for current section."""
        if self.current_section == "Terms":
            return TermsValidator()
        elif self.current_section == "Programs":
            return ProgramsValidator()
        elif self.current_section == "Cohorts":
            return CohortsValidator()
        elif self.current_section == "Courses":
            return CoursesValidator()
        elif self.current_section == "Student Data":
            return StudentDataValidator()
        elif self.current_section == "Course Registration Data":
            return CourseRegistrationValidator()
        return None
    
    def mark_section_complete(self, section_name: str, data: Optional[pd.DataFrame] = None):
        """
        Mark a section as complete and store its data.
        
        Args:
            section_name: Name of the section
            data: DataFrame containing the validated/generated data for this section
        """
        self.section_status[section_name] = True
        if data is not None:
            self.completed_section_data[section_name] = data.copy()
    
    def get_completed_section_data(self, section_name: str) -> Optional[pd.DataFrame]:
        """
        Get the completed data for a section.
        
        Args:
            section_name: Name of the section
            
        Returns:
            DataFrame with the section's data, or None if not completed
        """
        return self.completed_section_data.get(section_name)
    
    def get_all_completed_data(self) -> Dict[str, pd.DataFrame]:
        """
        Get all completed section data.
        
        Returns:
            Dictionary mapping section names to their DataFrames
        """
        return {k: v for k, v in self.completed_section_data.items() if v is not None}
    
    def is_section_complete(self, section_name: str) -> bool:
        """Check if a section is complete."""
        return self.section_status.get(section_name, False)
    
    def can_access_section(self, section_name: str, sections_order: List[str]) -> Tuple[bool, Optional[str]]:
        """
        Check if a section can be accessed.
        
        Returns:
            Tuple of (can_access, blocking_section_name)
        """
        # If section is not in the order list, allow access (for independent sections)
        if section_name not in sections_order:
            return True, None
        
        try:
            current_index = sections_order.index(section_name)
            for i in range(current_index):
                prev_section = sections_order[i]
                is_complete = self.is_section_complete(prev_section)
                # Debug: print status for troubleshooting
                if not is_complete:
                    return False, prev_section
            return True, None
        except ValueError:
            # Section not in order list
            return True, None


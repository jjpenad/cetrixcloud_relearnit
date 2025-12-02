"""
Controller: Coordinates between Model and View, handles user interactions.
"""

from typing import Optional
import pandas as pd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from mvc.models.validation_model import ValidationModel
from mvc.views.main_view import MainView
from mvc.views.column_mapping_dialog import ColumnMappingDialog
from mvc.views.terms_generator_dialog import TermsGeneratorDialog
from mvc.views.programs_generator_dialog import ProgramsGeneratorDialog
from config.section_config import get_section_config
from modules.terms_generator import TermsGenerator
import os
import tkinter as tk


class MainController:
    """Main controller coordinating Model and View."""
    
    def __init__(self, root):
        self.model = ValidationModel()
        self.view = MainView(root)
        
        # Connect view callbacks to controller methods
        self.view.on_section_switch = self.handle_section_switch
        self.view.on_file_upload = self.handle_file_upload
        self.view.on_validate = self.handle_validate
        self.view.on_generate_csv = self.handle_generate_csv
        self.view.on_generate_records = self.handle_generate_records
        self.view.on_toggle_errors_warnings = self.handle_toggle_errors_warnings
        
        # Initialize UI
        self.initialize_ui()
    
    def initialize_ui(self):
        """Initialize the UI for the default section."""
        self.show_section("Terms")
    
    def show_section(self, section_name: str):
        """Show a validation section."""
        # Check if section can be accessed
        # Academic Setup sections must be completed in order
        academic_sections = ["Terms", "Programs", "Cohorts", "Courses"]
        # Student Data requires Terms to be completed
        student_sections = ["Student Data"]
        # Course Registration Data requires Student Data and Cohorts to be completed
        registration_sections = ["Course Registration Data"]
        
        # Determine which order to use
        if section_name in academic_sections:
            sections_order = academic_sections
        elif section_name in student_sections:
            # Student Data requires Terms to be completed first
            # Check if Terms is complete
            if not self.model.is_section_complete("Terms"):
                self.view.show_warning(
                    "Section Locked",
                    f"Please complete 'Terms' section before proceeding to '{section_name}'."
                )
                return
            # Terms is complete, allow access to Student Data
            sections_order = ["Terms"] + student_sections
        elif section_name in registration_sections:
            # Course Registration Data requires Student Data and Cohorts to be completed (Courses is optional)
            if not self.model.is_section_complete("Student Data"):
                self.view.show_warning(
                    "Section Locked",
                    f"Please complete 'Student Data' section before proceeding to '{section_name}'."
                )
                return
            if not self.model.is_section_complete("Cohorts"):
                self.view.show_warning(
                    "Section Locked",
                    f"Please complete 'Cohorts' section before proceeding to '{section_name}'."
                )
                return
            # Courses section is not required, so create a custom order that excludes Courses
            # Only require: Terms, Programs, Cohorts, Student Data
            sections_order = ["Terms", "Programs", "Cohorts"] + student_sections + registration_sections
        else:
            sections_order = academic_sections + student_sections + registration_sections
        
        can_access, blocking_section = self.model.can_access_section(section_name, sections_order)
        
        if not can_access:
            self.view.show_warning(
                "Section Locked",
                f"Please complete '{blocking_section}' section before proceeding to '{section_name}'."
            )
            return
        
        # Set current section
        self.model.set_current_section(section_name)
        
        # Clear view
        self.view.clear_content()
        
        # Get section config
        config = self.model.get_section_config()
        if not config:
            return
        
        # Show section header
        self.view.show_section_header(config.display_name, config.description)
        
        # Display business rules
        self.view.display_business_rules(section_name)
        
        # Show section-specific UI
        if section_name == "Terms":
            self.setup_terms_section()
        elif section_name == "Programs":
            self.setup_programs_section()
        elif section_name == "Cohorts":
            self.setup_cohorts_section()
        elif section_name == "Courses":
            self.setup_courses_section()
        elif section_name == "Student Data":
            self.setup_student_data_section()
        elif section_name == "Course Registration Data":
            self.setup_course_registration_section()
        
        # Restore preview if section has existing data
        self.restore_section_data(section_name)
        
        # Update section buttons
        self.view.update_section_buttons(section_name, self.model.section_status)
    
    def handle_section_switch(self, section_name: str):
        """Handle section switch request."""
        self.show_section(section_name)
    
    def setup_terms_section(self):
        """Setup Terms section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def setup_programs_section(self):
        """Setup Programs section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def setup_cohorts_section(self):
        """Setup Cohorts section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def setup_courses_section(self):
        """Setup Courses section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def setup_student_data_section(self):
        """Setup Student Data section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def setup_course_registration_section(self):
        """Setup Course Registration Data section UI."""
        self.view.show_file_upload_ui()
        self.view.setup_preview_area()
    
    def restore_section_data(self, section_name: str):
        """Restore preview and validation results for a section if it has existing data."""
        # Check if we have data for this section
        if self.model.uploaded_df is not None:
            # Restore preview
            self.view.display_preview(self.model.uploaded_df)
            
            # Update file label
            if self.model.uploaded_file_path:
                self.view.update_file_label(f"Selected: {os.path.basename(self.model.uploaded_file_path)}", '#27ae60')
            else:
                self.view.update_file_label("Generated records (not from file)", '#9b59b6')
            
            # Enable validate button
            self.view.set_validate_button_enabled(True)
            
            # Restore validation results if they exist
            if self.model.validation_results:
                errors = self.model.validation_results.get('errors', [])
                warnings = self.model.validation_results.get('warnings', [])
                self.view.display_validation_results(errors, warnings)
                
                # Expand errors/warnings if there are any
                if errors or warnings:
                    error_count = len(errors)
                    warning_count = len(warnings)
                    self.view.toggle_errors_warnings_section(True, error_count, warning_count)
                
                # Enable generate CSV button
                if self.model.validation_results.get('data'):
                    self.view.set_generate_button_enabled(True)
            else:
                # No validation results, but we have data - enable generate if section is complete
                if self.model.is_section_complete(section_name):
                    self.view.set_generate_button_enabled(True)
    
    def handle_file_upload(self):
        """Handle file upload request."""
        config = self.model.get_section_config()
        if not config:
            return
        
        # Ask for file
        file_path = self.view.ask_open_file(
            title=f"Select {config.display_name} File",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        # Validate file extension
        from utils.file_handler import FileHandler
        if not FileHandler.validate_file_extension(file_path):
            self.view.show_error("Invalid File", "Please select a CSV or Excel file.")
            return
        
        # Read file
        df, error = self.model.read_file(file_path)
        if error:
            self.view.show_error("File Error", error)
            return
        
        # Show column mapping dialog
        mapping = self.show_column_mapping_dialog(df.columns.tolist(), config)
        if mapping is None:
            return
        
        # Store mapping and apply it
        self.model.column_mapping = mapping
        df_mapped = self.model.apply_column_mapping(df, mapping)
        
        # For Student Data section, deduplicate by Student Id and generate Student Term
        if self.model.current_section == "Student Data" and 'Student Id' in df_mapped.columns:
            # Remove duplicates based on Student Id, keeping first occurrence
            original_count = len(df_mapped)
            df_mapped = df_mapped.drop_duplicates(subset=['Student Id'], keep='first')
            removed_count = original_count - len(df_mapped)
            if removed_count > 0:
                self.view.show_info(
                    "Duplicates Removed",
                    f"Removed {removed_count} duplicate record(s) based on Student Id. Keeping first occurrence."
                )
            
            # Generate Student Term column automatically
            if 'Start Term' in df_mapped.columns and 'G28' in df_mapped.columns:
                from modules.student_data_validator import StudentDataValidator
                student_terms = []
                for idx, row in df_mapped.iterrows():
                    start_term = row.get('Start Term', '')
                    g28 = row.get('G28', '')
                    student_term = StudentDataValidator.generate_student_term(start_term, g28)
                    student_terms.append(student_term)
                df_mapped['Student Term'] = student_terms
        
        # For Course Registration Data section, generate Course Code, Course Enrollment Term, and Course Enrollment Key automatically
        if self.model.current_section == "Course Registration Data":
            # Generate Course Code (cleaned: remove hyphens and whitespace)
            course_codes = []
            if 'SUBJ_CODE' in df_mapped.columns and 'COURSE_NUMBER' in df_mapped.columns:
                for idx, row in df_mapped.iterrows():
                    subj_code = row.get('SUBJ_CODE', '')
                    course_number = row.get('COURSE_NUMBER', '')
                    if subj_code and not pd.isna(subj_code) and course_number and not pd.isna(course_number):
                        # Clean SUBJ_CODE and COURSE_NUMBER before combining
                        cleaned_subj_code = str(subj_code).strip().replace('-', '').replace(' ', '').replace('\t', '').replace('\n', '').replace('\r', '')
                        cleaned_course_number = str(course_number).strip().replace('-', '').replace(' ', '').replace('\t', '').replace('\n', '').replace('\r', '')
                        course_code = f"{cleaned_subj_code}{cleaned_course_number}"
                    else:
                        course_code = ''
                    course_codes.append(course_code)
                df_mapped['Course Code'] = course_codes
            
            # Generate Course Enrollment Term from Term and G28 (same logic as Student Data)
            course_enrollment_terms = []
            if 'Term' in df_mapped.columns and 'G28' in df_mapped.columns:
                from modules.student_data_validator import StudentDataValidator
                for idx, row in df_mapped.iterrows():
                    term = row.get('Term', '')
                    g28 = row.get('G28', '')
                    course_enrollment_term = StudentDataValidator.generate_student_term(term, g28)
                    course_enrollment_terms.append(course_enrollment_term)
                df_mapped['Course Enrollment Term'] = course_enrollment_terms
            
            # Generate Course Enrollment Key: {Student Id}-{Course Code}-{Course Enrollment Term}
            if 'Student Id' in df_mapped.columns and 'Course Code' in df_mapped.columns and 'Course Enrollment Term' in df_mapped.columns:
                course_enrollment_keys = []
                for idx, row in df_mapped.iterrows():
                    student_id = row.get('Student Id', '')
                    course_code = row.get('Course Code', '')
                    course_enrollment_term = row.get('Course Enrollment Term', '')
                    if student_id and not pd.isna(student_id) and course_code and not pd.isna(course_code) and course_enrollment_term and not pd.isna(course_enrollment_term):
                        student_id_clean = str(student_id).strip().upper()
                        course_code_clean = str(course_code).strip()
                        term_clean = str(course_enrollment_term).strip()
                        course_enrollment_key = f"{student_id_clean}-{course_code_clean}-{term_clean}"
                    else:
                        course_enrollment_key = ''
                    course_enrollment_keys.append(course_enrollment_key)
                df_mapped['Course Enrollment Key'] = course_enrollment_keys
                # Generate Enrollment Display (same value as Course Enrollment Key)
                df_mapped['Enrollment Display'] = course_enrollment_keys
        
        # Store data
        self.model.uploaded_file_path = file_path
        self.model.uploaded_df = df_mapped
        
        # Clear previous validation results when uploading a new file
        self.model.validation_results = None
        if self.view.errors_tree:
            for item in self.view.errors_tree.get_children():
                self.view.errors_tree.delete(item)
        if self.view.warnings_tree:
            for item in self.view.warnings_tree.get_children():
                self.view.warnings_tree.delete(item)
        # Collapse errors/warnings section
        self.view.toggle_errors_warnings_section(False, 0, 0)
        
        # Update UI
        self.view.update_file_label(f"Selected: {os.path.basename(file_path)}", '#27ae60')
        self.view.set_validate_button_enabled(True)
        self.view.display_preview(df_mapped)
    
    def show_column_mapping_dialog(self, file_columns: list, config) -> Optional[dict]:
        """Show column mapping dialog."""
        dialog = ColumnMappingDialog(
            self.view.root,
            file_columns,
            config.required_columns,
            config.optional_columns
        )
        return dialog.show()
    
    def handle_validate(self):
        """Handle validation request."""
        if not self.model.uploaded_file_path:
            self.view.show_warning("No File", "Please upload a file first.")
            return
        
        # Get dataframe
        df = self.model.uploaded_df
        if df is None:
            df, error = self.model.read_file(self.model.uploaded_file_path)
            if error:
                self.view.show_error("File Error", error)
                return
        
        # Validate
        try:
            validated_data, errors, warnings = self.model.validate_data(df)
        except ValueError as e:
            self.view.show_error("Error", str(e))
            return
        
        # Store results
        self.model.validation_results = {
            'data': validated_data,
            'errors': errors,
            'warnings': warnings
        }
        
        # Also save to section-specific storage
        self.model.section_validation_results[self.model.current_section] = self.model.validation_results
        
        # Display results
        self.view.display_validation_results(errors, warnings)
        
        # Expand errors/warnings section
        error_count = len(errors)
        warning_count = len(warnings)
        self.view.toggle_errors_warnings_section(True, error_count, warning_count)
        
        # Enable generate button
        if validated_data:
            self.view.set_generate_button_enabled(True)
        
        # Update section status based on validation results
        section_name = self.model.current_section
        
        if error_count == 0:
            # Mark section as complete ONLY when there are no errors
            # Convert validated data (list of dicts) to DataFrame for storage
            # Extract only the data columns, excluding internal fields
            config = self.model.get_section_config()
            validated_df = None
            
            if config and validated_data:
                # First, try to extract columns matching config exactly, plus any generated columns
                data_rows = []
                config_columns = config.get_all_columns()
                
                for item in validated_data:
                    row_dict = {}
                    # Get all columns from config (required + optional)
                    for col in config_columns:
                        if col in item:
                            row_dict[col] = item[col]
                    # Also include any other columns that are not internal fields (like generated columns)
                    for key, value in item.items():
                        if key not in ['row', 'Status'] and key not in row_dict:
                            row_dict[key] = value
                    if row_dict:  # Only add if we have data
                        data_rows.append(row_dict)
                
                if data_rows:
                    validated_df = pd.DataFrame(data_rows)
                else:
                    # Fallback: Create DataFrame directly from validated_data, excluding internal fields
                    # This handles cases where column names might not match exactly
                    clean_data = []
                    for item in validated_data:
                        clean_item = {k: v for k, v in item.items() 
                                    if k not in ['row', 'Status']}
                        # Only include columns that are in config (case-insensitive match)
                        filtered_item = {}
                        for k, v in clean_item.items():
                            # Check if this key matches any config column (case-insensitive)
                            if any(k.lower() == col.lower() for col in config_columns):
                                filtered_item[k] = v
                            # Also include if it's a valid data column (not internal)
                            elif k not in ['row', 'Status']:
                                filtered_item[k] = v
                        if filtered_item:
                            clean_data.append(filtered_item)
                    
                    if clean_data:
                        validated_df = pd.DataFrame(clean_data)
                    else:
                        # Last resort: create DataFrame from all validated_data fields except internal ones
                        fallback_data = []
                        for item in validated_data:
                            fallback_item = {k: v for k, v in item.items() 
                                           if k not in ['row', 'Status']}
                            if fallback_item:
                                fallback_data.append(fallback_item)
                        if fallback_data:
                            validated_df = pd.DataFrame(fallback_data)
            
            # Mark section as complete (with or without DataFrame)
            # This ensures the section is marked complete even if DataFrame creation fails
            section_name = self.model.current_section
            
            # Explicitly set status to True FIRST (before calling mark_section_complete)
            self.model.section_status[section_name] = True
            
            # Then call mark_section_complete (which also sets status, but this ensures it's set)
            self.model.mark_section_complete(section_name, validated_df)
            
            # Double-check: explicitly set status to True again (in case mark_section_complete had issues)
            self.model.section_status[section_name] = True
            
            # Also save to section-specific storage for data persistence
            if validated_df is not None:
                self.model.completed_section_data[section_name] = validated_df.copy()
                # Update preview with validated data (includes generated columns like Student Term)
                self.view.display_preview(validated_df)
            
            # Final verification: ensure status is definitely set
            if not self.model.is_section_complete(section_name):
                # Force set if somehow it wasn't set
                self.model.section_status[section_name] = True
            
            # Also save to section-specific storage for persistence across section switches
            self.model.section_validation_results[section_name] = self.model.validation_results
            
            # Update UI buttons - ensure status is updated
            self.view.update_section_buttons(section_name, self.model.section_status)
            
            # Force refresh the model's section_status dictionary to ensure it's saved
            # This is a final safeguard to ensure the status persists
            self.model.section_status = self.model.section_status.copy()
        else:
            # If there are errors, explicitly mark section as NOT complete
            self.model.section_status[section_name] = False
            # Update UI buttons to reflect incomplete status
            self.view.update_section_buttons(section_name, self.model.section_status)
    
    def handle_toggle_errors_warnings(self):
        """Handle toggle errors/warnings section."""
        current_state = self.view.errors_warnings_expanded
        error_count = len(self.model.validation_results.get('errors', [])) if self.model.validation_results else 0
        warning_count = len(self.model.validation_results.get('warnings', [])) if self.model.validation_results else 0
        self.view.toggle_errors_warnings_section(not current_state, error_count, warning_count)
    
    def handle_generate_csv(self):
        """Handle generate CSV request."""
        # Check if we have data (either validated or generated)
        has_validated_data = self.model.validation_results is not None
        has_generated_data = self.model.uploaded_df is not None and self.model.uploaded_file_path is None
        
        if not has_validated_data and not has_generated_data:
            self.view.show_warning("No Data", "Please upload/validate a file or generate records first.")
            return
        
        # If we have generated data but no validation results, create a simple validation result structure
        if has_generated_data and not has_validated_data:
            # Create validation results from generated data
            df = self.model.uploaded_df
            validated_data = []
            for idx, row in df.iterrows():
                row_num = idx + 2  # +2 because rows start at 1, and we have header
                row_dict = {'row': row_num, 'Status': 'Valid'}
                for col in df.columns:
                    row_dict[col] = row[col] if pd.notna(row[col]) else ''
                validated_data.append(row_dict)
            
            self.model.validation_results = {
                'data': validated_data,
                'errors': [],
                'warnings': []
            }
        
        # Ask for output location
        output_path = self.view.ask_save_file(
            title="Save Output CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        
        if not output_path:
            return
        
        # Prepare output data
        from utils.file_handler import FileHandler
        
        output_data = []
        for item in self.model.validation_results['data']:
            output_row = {
                'Row': item.get('row', ''),
                'Status': item.get('Status', '')
            }
            
            # Add all data columns from validated_data (includes auto-generated columns)
            # For Course Registration Data, this includes Course Code, Course Enrollment Term, Course Enrollment Key
            for key, value in item.items():
                if key not in ['row', 'Status']:
                    output_row[key] = value if value is not None else ''
            
            # Add errors
            row_errors = [e for e in self.model.validation_results['errors'] 
                         if e.get('row') == item.get('row')]
            if row_errors:
                output_row['Errors'] = '; '.join([e.get('message', '') for e in row_errors])
            else:
                output_row['Errors'] = ''
            
            # Add warnings
            row_warnings = [w for w in self.model.validation_results['warnings'] 
                           if w.get('row') == item.get('row')]
            if row_warnings:
                output_row['Warnings'] = '; '.join([w.get('message', '') for w in row_warnings])
            else:
                output_row['Warnings'] = ''
            
            output_data.append(output_row)
        
        # Write CSV
        error = FileHandler.write_csv(output_data, output_path)
        
        if error:
            self.view.show_error("Error", f"Failed to save CSV: {error}")
        else:
            self.view.show_info("Success", f"Output CSV saved successfully!\n\n{output_path}")
    
    def _generate_course_registration_csvs(self):
        """Generate two CSV files for Course Registration Data: Deals Data and Course Enrollments."""
        from utils.file_handler import FileHandler
        from pathlib import Path
        
        # Ask for output directory
        output_dir = self.view.ask_directory(
            title="Select Output Directory for Course Registration CSV Files"
        )
        
        if not output_dir:
            return
        
        output_dir = Path(output_dir)
        
        # Prepare Deals Data (Student Id, Cohort, Advisor)
        deals_data = []
        deals_students = {}  # Track unique student-cohort-advisor combinations
        
        # Prepare Course Enrollments (Student Id, PTRM_Code, Grade, SUBJ_CODE, COURSE_NUMBER, Course Code)
        enrollments_data = []
        
        for item in self.model.validation_results['data']:
            student_id = item.get('Student Id', '').strip()
            cohort = item.get('Cohort', '').strip()
            advisor = item.get('Advisor', '').strip()
            ptrm_code = item.get('PTRM_Code', '').strip()
            grade = item.get('Grade', '').strip()
            subj_code = item.get('SUBJ_CODE', '').strip()
            course_number = item.get('COURSE_NUMBER', '').strip()
            course_code = item.get('Course Code', '').strip()
            
            # Add to Deals Data (only if we have Student Id and Cohort)
            if student_id and cohort:
                deal_key = f"{student_id}_{cohort}_{advisor}"
                if deal_key not in deals_students:
                    deals_data.append({
                        'Student Id': student_id,
                        'Cohort': cohort,
                        'Advisor': advisor if advisor else ''
                    })
                    deals_students[deal_key] = True
            
            # Add to Course Enrollments (only if we have required fields)
            if student_id and subj_code and course_number:
                enrollments_data.append({
                    'Student Id': student_id,
                    'PTRM_Code': ptrm_code if ptrm_code else '',
                    'Grade': grade if grade else '',
                    'SUBJ_CODE': subj_code,
                    'COURSE_NUMBER': course_number,
                    'Course Code': course_code if course_code else f"{subj_code}{course_number}"
                })
        
        # Write Deals Data CSV
        deals_path = output_dir / "Deals Data.csv"
        error = FileHandler.write_csv(deals_data, str(deals_path))
        if error:
            self.view.show_error("Error", f"Failed to save Deals Data CSV: {error}")
            return
        
        # Write Course Enrollments CSV
        enrollments_path = output_dir / "Course Enrollments.csv"
        error = FileHandler.write_csv(enrollments_data, str(enrollments_path))
        if error:
            self.view.show_error("Error", f"Failed to save Course Enrollments CSV: {error}")
            return
        
        # Show success message
        self.view.show_info(
            "Success",
            f"Output CSV files saved successfully!\n\n"
            f"Deals Data: {deals_path}\n"
            f"Course Enrollments: {enrollments_path}"
        )
    
    def handle_generate_records(self):
        """Handle generate records request."""
        section_name = self.model.current_section
        
        if section_name == "Terms":
            # Show Terms generator dialog
            dialog = TermsGeneratorDialog(self.view.root)
            config = dialog.show()
            
            if config is None:  # User cancelled
                return
            
            # Generate records
            generator = TermsGenerator()
            df = generator.generate(config)
            
            if df.empty:
                self.view.show_warning("No Records", "No records were generated for the specified date range.")
                return
            
            # Store generated data (replaces any previous data)
            self.model.uploaded_df = df
            self.model.uploaded_file_path = None  # No file, it's generated
            self.model.column_mapping = None
            
            # Also save to section-specific storage
            self.model.section_session_data[self.model.current_section] = df.copy()
            self.model.section_file_paths[self.model.current_section] = None
            
            # Clear any previous validation results
            self.model.validation_results = None
            if self.view.errors_tree:
                for item in self.view.errors_tree.get_children():
                    self.view.errors_tree.delete(item)
            if self.view.warnings_tree:
                for item in self.view.warnings_tree.get_children():
                    self.view.warnings_tree.delete(item)
            
            # Update UI - replace previous preview with new generated data
            self.view.update_file_label("Generated records (not from file)", '#9b59b6')
            self.view.set_validate_button_enabled(True)
            self.view.display_preview(df)  # This replaces previous preview
            
            # Mark section as complete when generation is done and save the data
            self.model.mark_section_complete(self.model.current_section, df)
            self.view.update_section_buttons(self.model.current_section, self.model.section_status)
            
            # Enable generate CSV button since we have generated data
            self.view.set_generate_button_enabled(True)
        elif section_name == "Programs":
            # Show Programs generator dialog
            dialog = ProgramsGeneratorDialog(self.view.root)
            generate_codes = dialog.show()
            
            if generate_codes is None:  # User cancelled
                return
            
            # If user wants to generate codes, we need to have uploaded data first
            if not self.model.uploaded_df:
                self.view.show_warning("No Data", "Please upload a Programs file first before generating codes.")
                return
            
            # Generate codes for rows that don't have them
            df = self.model.uploaded_df.copy()
            
            if generate_codes:
                # Generate codes for rows missing Code
                for idx, row in df.iterrows():
                    code = self._get_value(row, 'Code')
                    name = self._get_value(row, 'Name')
                    
                    # If Code is missing or empty, use Name as Code
                    if not code or pd.isna(code) or str(code).strip() == '':
                        if name and not pd.isna(name):
                            df.at[idx, 'Code'] = str(name).strip()
                
                # Update stored data
                self.model.uploaded_df = df
                self.model.section_session_data[self.model.current_section] = df.copy()
                
                # Update preview
                self.view.display_preview(df)
                self.view.update_file_label("Codes generated for programs without codes", '#9b59b6')
                
                # Mark section as complete
                self.model.mark_section_complete(self.model.current_section, df)
                self.view.update_section_buttons(self.model.current_section, self.model.section_status)
                
                # Enable generate CSV button
                self.view.set_generate_button_enabled(True)
            else:
                # User chose not to generate codes
                self.view.show_info("Info", "No codes were generated. Please ensure all programs have codes before proceeding.")
        else:
            self.view.show_info("Coming Soon", f"Record generation for {section_name} section will be available soon.")
    
    def _get_value(self, row, column: str):
        """Helper method to get value from row."""
        if column in row.index:
            value = row[column]
            if pd.isna(value):
                return None
            return value
        return None


# Fix imports
import os
import tkinter as tk


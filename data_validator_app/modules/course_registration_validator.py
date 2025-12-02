"""
Course Registration Data Validator.
Validates Course Registration Data including student-course relationships.
"""

import pandas as pd
from typing import Dict, List, Optional, Tuple
import re


class CourseRegistrationValidator:
    """Validates Course Registration Data."""
    
    REQUIRED_COLUMNS = ['Student Id', 'Term', 'G28', 'SUBJ_CODE', 'COURSE_NUMBER', 'RSTS_DESC']
    OPTIONAL_COLUMNS = ['Advisor', 'PTRM_Code', 'Grade', 'Course Code']
    
    # Allowed values for Grade (optional field)
    ALLOWED_GRADES = [
        'A', 'P', 'N', 'F', 'A-', 'C+', 'B', 'C', 'W', 'I', 
        'D+', 'B+', 'D', 'A+', 'B-', 'D-', 'F-', 'F+'
    ]
    
    # Allowed values for RSTS_DESC
    ALLOWED_RSTS_DESC = [
        '**Web Registered**',
        '**Registered**',
        'Student Drop - 100% Refund',
        'Drop/Delete 100% Refund',
        'Withdrawal - 0% Refund',
        'Drop per Administration',
        'Administrative Drop',
        'Drop - 50% Refund'
    ]
    
    # Term codes mapping
    TERM_CODE_MAPPING = {
        '10': 'Summer',
        '20': 'Fall',
        '30': 'Spring'
    }
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.validated_data = []
        self.completed_data = {}  # Store completed section data for cross-validation
    
    def set_completed_data(self, completed_data: Dict):
        """Set completed section data for cross-section validation."""
        self.completed_data = completed_data
    
    def validate(self, df: pd.DataFrame) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Validate the course registration data DataFrame.
        
        Args:
            df: DataFrame containing course registration data
            
        Returns:
            Tuple of (validated_data, errors, warnings)
        """
        self.errors = []
        self.warnings = []
        self.validated_data = []
        
        # Get completed section data
        student_data = self.completed_data.get("Student Data")
        terms_data = self.completed_data.get("Terms")
        
        # Create lookup sets for validation
        student_ids = set()
        if student_data is not None and not student_data.empty:
            if 'Student Id' in student_data.columns:
                student_ids = set(student_data['Student Id'].astype(str).str.strip().str.upper())
        
        # Create term lookup for Student Term validation
        term_lookup = set()
        if terms_data is not None and not terms_data.empty:
            if 'Term Name' in terms_data.columns:
                term_lookup = set(terms_data['Term Name'].astype(str).str.strip())
        
        # Validate each row
        for row_num, (idx, row) in enumerate(df.iterrows(), start=1):
            row_errors = []
            row_warnings = []
            
            # Validate Student Id (mandatory, must exist in Student Data)
            student_id = self._get_value(row, 'Student Id')
            if not student_id or pd.isna(student_id) or str(student_id).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Student Id',
                    'message': 'Student Id is required and cannot be empty.',
                    'value': '',
                    'is_relationship_error': False
                })
                student_id = ''
            else:
                student_id_str = str(student_id).strip().upper()
                # Check if student exists in Student Data
                if student_ids and student_id_str not in student_ids:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Student Id',
                        'message': f'Student Id "{student_id_str}" does not exist in Student Data section. Please ensure the student is registered.',
                        'value': student_id_str,
                        'is_relationship_error': True
                    })
            
            # Validate Term (mandatory, format YYYYTT)
            term = self._get_value(row, 'Term')
            if not term or pd.isna(term) or str(term).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Term',
                    'message': 'Term is required and cannot be empty. Format: YYYYTT (e.g., 202610 for Summer, 202620 for Fall, 202630 for Spring).',
                    'value': '',
                    'is_relationship_error': False
                })
                term = ''
            else:
                term_str = str(term).strip()
                # Validate format: YYYYTT (6 digits)
                if not re.match(r'^\d{6}$', term_str):
                    row_errors.append({
                        'row': row_num,
                        'column': 'Term',
                        'message': f'Term "{term_str}" must be in format YYYYTT (6 digits). Example: 202610 for Summer 2026.',
                        'value': term_str,
                        'is_relationship_error': False
                    })
                else:
                    # Validate term code part (last 2 digits)
                    term_code_part = term_str[-2:]
                    if term_code_part not in self.TERM_CODE_MAPPING:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Term',
                            'message': f'Term code "{term_code_part}" is invalid. Must be: 10 (Summer), 20 (Fall), or 30 (Spring).',
                            'value': term_str,
                            'is_relationship_error': False
                        })
            
            # Validate G28 (optional, determines Term 1 or Term 2)
            g28 = self._get_value(row, 'G28')
            # G28 validation: W/w = Term 1, Z = Term 2, empty = Term 1 (default)
            # Determine term number from G28
            term_number = 'Term 1'  # Default
            if g28 and not pd.isna(g28) and str(g28).strip() != '':
                g28_str = str(g28).strip().upper()
                if g28_str.endswith('Z'):
                    term_number = 'Term 2'
                # W/w or anything else defaults to Term 1
            
            # Generate Student Term from Term and G28
            student_term = ''
            if term and not pd.isna(term) and str(term).strip() != '':
                term_str = str(term).strip()
                if len(term_str) >= 6:
                    term_code_part = term_str[-2:]
                    year_part = term_str[:-2]
                    
                    if term_code_part in self.TERM_CODE_MAPPING:
                        season = self.TERM_CODE_MAPPING[term_code_part]
                        # Format: "Summer 2025 Term 1"
                        student_term = f"{season} {year_part} {term_number}"
            
            # Validate Course Enrollment Term exists in Terms section
            course_enrollment_term = student_term  # Renamed for clarity
            if course_enrollment_term:
                term_found = course_enrollment_term in term_lookup
                if not term_found:
                    # Try alternative formats
                    # "Summer 2025 Term1" (no space)
                    alt_format1 = course_enrollment_term.replace('Term ', 'Term')
                    term_found = alt_format1 in term_lookup
                    
                    if not term_found:
                        # "Summer2025 Term 1" (no space between season and year)
                        parts = course_enrollment_term.split(' ')
                        if len(parts) >= 3:
                            alt_format2 = f"{parts[0]}{parts[1]} {parts[2]}"
                            term_found = alt_format2 in term_lookup
                    
                    if not term_found:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Course Enrollment Term',
                            'message': f'Course Enrollment Term "{course_enrollment_term}" does not exist in Terms section. Please ensure the term exists.',
                            'value': course_enrollment_term,
                            'is_relationship_error': True
                        })
            elif term and not pd.isna(term) and str(term).strip() != '':
                # Term is valid but we couldn't generate Course Enrollment Term (shouldn't happen, but just in case)
                row_warnings.append({
                    'row': row_num,
                    'column': 'Course Enrollment Term',
                    'message': 'Could not generate Course Enrollment Term from Term and G28.',
                    'value': '',
                    'is_relationship_error': False
                })
            
            # Validate Advisor (optional, no validation needed)
            advisor = self._get_value(row, 'Advisor')
            
            # Validate PTRM_Code (optional, no validation needed)
            ptrm_code = self._get_value(row, 'PTRM_Code')
            
            # Validate Grade (optional, but if provided, must be one of allowed values)
            grade = self._get_value(row, 'Grade')
            if grade and not pd.isna(grade) and str(grade).strip() != '':
                grade_str = str(grade).strip()
                if grade_str not in self.ALLOWED_GRADES:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Grade',
                        'message': f'Grade "{grade_str}" is not valid. Allowed values: {", ".join(self.ALLOWED_GRADES)}.',
                        'value': grade_str,
                        'is_relationship_error': False
                    })
            else:
                grade = ''
            
            # Validate RSTS_DESC (mandatory, must be one of allowed values)
            rsts_desc = self._get_value(row, 'RSTS_DESC')
            if not rsts_desc or pd.isna(rsts_desc) or str(rsts_desc).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'RSTS_DESC',
                    'message': 'RSTS_DESC is required and cannot be empty.',
                    'value': '',
                    'is_relationship_error': False
                })
                rsts_desc = ''
            else:
                rsts_desc_str = str(rsts_desc).strip()
                if rsts_desc_str not in self.ALLOWED_RSTS_DESC:
                    row_errors.append({
                        'row': row_num,
                        'column': 'RSTS_DESC',
                        'message': f'RSTS_DESC "{rsts_desc_str}" is not valid. Allowed values: {", ".join(self.ALLOWED_RSTS_DESC)}.',
                        'value': rsts_desc_str,
                        'is_relationship_error': False
                    })
            
            # Validate SUBJ_CODE (mandatory)
            subj_code = self._get_value(row, 'SUBJ_CODE')
            if not subj_code or pd.isna(subj_code) or str(subj_code).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'SUBJ_CODE',
                    'message': 'SUBJ_CODE is required and cannot be empty.',
                    'value': '',
                    'is_relationship_error': False
                })
                subj_code = ''
            
            # Validate COURSE_NUMBER (mandatory, must be numeric)
            course_number = self._get_value(row, 'COURSE_NUMBER')
            if not course_number or pd.isna(course_number) or str(course_number).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'COURSE_NUMBER',
                    'message': 'COURSE_NUMBER is required and cannot be empty.',
                    'value': '',
                    'is_relationship_error': False
                })
                course_number = ''
            else:
                # Validate that COURSE_NUMBER is numeric
                try:
                    float(course_number)
                except (ValueError, TypeError):
                    row_errors.append({
                        'row': row_num,
                        'column': 'COURSE_NUMBER',
                        'message': f'COURSE_NUMBER "{course_number}" must be a numeric value.',
                        'value': str(course_number),
                        'is_relationship_error': False
                    })
            
            # Generate Course Code: SUBJ_CODE + COURSE_NUMBER (cleaned)
            course_code = ''
            if subj_code and course_number:
                # Clean SUBJ_CODE and COURSE_NUMBER before combining
                cleaned_subj_code = self._clean_course_code(str(subj_code).strip())
                cleaned_course_number = self._clean_course_code(str(course_number).strip())
                course_code = f"{cleaned_subj_code}{cleaned_course_number}"
            
            # Generate Course Enrollment Key: {Student Id}-{Course Code}-{Course Enrollment Term}
            course_enrollment_key = ''
            if student_id and course_code and course_enrollment_term:
                student_id_clean = str(student_id).strip().upper()
                course_code_clean = str(course_code).strip()
                term_clean = str(course_enrollment_term).strip()
                course_enrollment_key = f"{student_id_clean}-{course_code_clean}-{term_clean}"
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # Add to validated data
            validated_row = {
                'row': row_num,
                'Student Id': student_id if student_id and not pd.isna(student_id) else '',
                'Term': term if term and not pd.isna(term) else '',
                'G28': g28 if g28 and not pd.isna(g28) else '',
                'Course Enrollment Term': course_enrollment_term,
                'Advisor': advisor if advisor and not pd.isna(advisor) else '',
                'PTRM_Code': ptrm_code if ptrm_code and not pd.isna(ptrm_code) else '',
                'Grade': grade if grade and not pd.isna(grade) else '',
                'RSTS_DESC': rsts_desc if rsts_desc and not pd.isna(rsts_desc) else '',
                'SUBJ_CODE': subj_code if subj_code and not pd.isna(subj_code) else '',
                'COURSE_NUMBER': course_number if course_number and not pd.isna(course_number) else '',
                'Course Code': course_code,
                'Course Enrollment Key': course_enrollment_key,
                'Enrollment Display': course_enrollment_key,  # Same value as Course Enrollment Key
                'Status': 'Valid' if not row_errors else 'Error'
            }
            self.validated_data.append(validated_row)
        
        return self.validated_data, self.errors, self.warnings
    
    def _get_value(self, row: pd.Series, column: str) -> Optional[str]:
        """Get value from row, handling case-insensitive column matching."""
        if column in row.index:
            value = row[column]
            if pd.isna(value):
                return None
            return str(value)
        return None
    
    def _clean_course_code(self, code: str) -> str:
        """Clean course code by removing hyphens and whitespace."""
        if not code:
            return ''
        # Remove hyphens and all whitespace
        return code.replace('-', '').replace(' ', '').replace('\t', '').replace('\n', '').replace('\r', '')


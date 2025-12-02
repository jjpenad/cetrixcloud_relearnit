"""
Courses validation module.
Validates course data according to business rules.
"""

import pandas as pd
from typing import List, Dict, Tuple, Optional


class CoursesValidator:
    """Validates Courses data."""
    
    # Required columns
    REQUIRED_COLUMNS = ['M365 Dynamics Id', 'Course Name', 'Course Number', 'Number of Credits', 
                       'Program']
    
    # Optional columns
    OPTIONAL_COLUMNS = ['Revenue Percentage', 'Rate per Credit']
    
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
        Validate the courses DataFrame.
        
        Args:
            df: DataFrame containing course data
            
        Returns:
            Tuple of (validated_data, errors, warnings)
        """
        self.errors = []
        self.warnings = []
        self.validated_data = []
        
        # Check if DataFrame is empty
        if df.empty:
            self.errors.append({
                'row': 0,
                'column': 'General',
                'message': 'File is empty or contains no data.',
                'value': '',
                'is_relationship_error': False
            })
            return [], self.errors, []
        
        # Normalize column names
        df.columns = df.columns.str.strip()
        
        # Check for required columns
        missing_columns = []
        for col in self.REQUIRED_COLUMNS:
            if col not in df.columns:
                missing_columns.append(col)
        
        if missing_columns:
            self.errors.append({
                'row': 0,
                'column': 'General',
                'message': f'Missing required columns: {", ".join(missing_columns)}',
                'value': '',
                'is_relationship_error': False
            })
            return [], self.errors, []
        
        # Get reference data for cross-validation
        programs_df = self.completed_data.get('Programs')
        
        # Build lookup dictionaries
        program_codes = set()
        if programs_df is not None and not programs_df.empty:
            # Get Code column (or Name if Code doesn't exist)
            if 'Code' in programs_df.columns:
                program_codes = set(programs_df['Code'].dropna().astype(str).str.strip())
            elif 'Name' in programs_df.columns:
                program_codes = set(programs_df['Name'].dropna().astype(str).str.strip())
        
        # Process each row
        m365_ids_seen = {}  # Track M365 Dynamics Ids for uniqueness check
        course_numbers_seen = {}  # Track Course Numbers for uniqueness check
        
        for idx, row in df.iterrows():
            row_num = idx + 2  # +2 because Excel/CSV rows start at 1, and we have header
            row_errors = []
            row_warnings = []
            
            # Validate M365 Dynamics Id (mandatory)
            m365_id = self._get_value(row, 'M365 Dynamics Id')
            if not m365_id or pd.isna(m365_id) or str(m365_id).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'M365 Dynamics Id',
                    'message': 'M365 Dynamics Id is mandatory and cannot be empty.',
                    'value': m365_id,
                    'is_relationship_error': False
                })
            else:
                # Check for duplicate M365 Dynamics Id
                m365_id_str = str(m365_id).strip()
                if m365_id_str in m365_ids_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'M365 Dynamics Id',
                        'message': f'M365 Dynamics Id "{m365_id_str}" is not unique. Already used in row {m365_ids_seen[m365_id_str]}.',
                        'value': m365_id,
                        'is_relationship_error': False
                    })
                else:
                    m365_ids_seen[m365_id_str] = row_num
            
            # Validate Course Name (mandatory)
            course_name = self._get_value(row, 'Course Name')
            if not course_name or pd.isna(course_name) or str(course_name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Course Name',
                    'message': 'Course Name is mandatory and cannot be empty.',
                    'value': course_name,
                    'is_relationship_error': False
                })
            
            # Validate Course Number (mandatory)
            course_number = self._get_value(row, 'Course Number')
            if not course_number or pd.isna(course_number) or str(course_number).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Course Number',
                    'message': 'Course Number is mandatory and cannot be empty.',
                    'value': course_number,
                    'is_relationship_error': False
                })
            else:
                # Clean Course Number: remove hyphens and whitespace
                course_number_str = self._clean_course_code(str(course_number).strip())
                # Check for duplicate Course Number
                if course_number_str in course_numbers_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Course Number',
                        'message': f'Course Number "{course_number_str}" is not unique. Already used in row {course_numbers_seen[course_number_str]}.',
                        'value': course_number,
                        'is_relationship_error': False
                    })
                else:
                    course_numbers_seen[course_number_str] = row_num
            
            # Validate Number of Credits (mandatory)
            number_of_credits = self._get_value(row, 'Number of Credits')
            if not number_of_credits or pd.isna(number_of_credits) or str(number_of_credits).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Number of Credits',
                    'message': 'Number of Credits is mandatory and cannot be empty.',
                    'value': number_of_credits,
                    'is_relationship_error': False
                })
            else:
                # Try to validate it's a number
                try:
                    credits_value = float(str(number_of_credits).strip())
                    if credits_value <= 0:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Number of Credits',
                            'message': 'Number of Credits must be a positive number.',
                            'value': number_of_credits,
                            'is_relationship_error': False
                        })
                except ValueError:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Number of Credits',
                        'message': 'Number of Credits must be a valid number.',
                        'value': number_of_credits,
                        'is_relationship_error': False
                    })
            
            # Validate Program (mandatory, must reference Programs by Code)
            program = self._get_value(row, 'Program')
            if not program or pd.isna(program) or str(program).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Program',
                    'message': 'Program is mandatory and cannot be empty.',
                    'value': program,
                    'is_relationship_error': False
                })
            else:
                program_str = str(program).strip()
                if program_str not in program_codes:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Program',
                        'message': f'Program "{program_str}" does not exist in Programs. Please ensure the Program Code exists.',
                        'value': program,
                        'is_relationship_error': True
                    })
            
            # Validate Revenue Percentage (optional)
            revenue_percentage = self._get_value(row, 'Revenue Percentage')
            if revenue_percentage and not pd.isna(revenue_percentage) and str(revenue_percentage).strip() != '':
                # Only validate if provided
                try:
                    float(str(revenue_percentage).strip())
                except ValueError:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Revenue Percentage',
                        'message': 'Revenue Percentage must be a valid number.',
                        'value': revenue_percentage,
                        'is_relationship_error': False
                    })
            
            # Validate Rate per Credit (optional)
            rate_per_credit = self._get_value(row, 'Rate per Credit')
            if rate_per_credit and not pd.isna(rate_per_credit) and str(rate_per_credit).strip() != '':
                # Only validate if provided
                try:
                    rate_value = float(str(rate_per_credit).strip())
                    if rate_value <= 0:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Rate per Credit',
                            'message': 'Rate per Credit must be a positive number.',
                            'value': rate_per_credit,
                            'is_relationship_error': False
                        })
                except ValueError:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Rate per Credit',
                        'message': 'Rate per Credit must be a valid number.',
                        'value': rate_per_credit,
                        'is_relationship_error': False
                    })
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # Add to validated data
            # Clean Course Number before storing
            cleaned_course_number = ''
            if course_number and not pd.isna(course_number):
                cleaned_course_number = self._clean_course_code(str(course_number).strip())
            
            validated_row = {
                'row': row_num,
                'M365 Dynamics Id': m365_id if m365_id and not pd.isna(m365_id) else '',
                'Course Name': course_name if course_name and not pd.isna(course_name) else '',
                'Course Number': cleaned_course_number,
                'Number of Credits': number_of_credits if number_of_credits and not pd.isna(number_of_credits) else '',
                'Program': program if program and not pd.isna(program) else '',
                'Revenue Percentage': revenue_percentage if revenue_percentage and not pd.isna(revenue_percentage) else '',
                'Rate per Credit': rate_per_credit if rate_per_credit and not pd.isna(rate_per_credit) else '',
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


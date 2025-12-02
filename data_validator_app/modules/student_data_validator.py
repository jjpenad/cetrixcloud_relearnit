"""
Student Data validation module.
Validates student data according to business rules.
"""

import pandas as pd
import re
from typing import List, Dict, Tuple, Optional


class StudentDataValidator:
    """Validates Student Data."""
    
    # Required columns
    REQUIRED_COLUMNS = ['Start Term', 'G28', 'Student Id', 'First Name', 'Last Name']
    
    # Optional columns
    OPTIONAL_COLUMNS = ['Email']
    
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
        Validate the student data DataFrame.
        
        Args:
            df: DataFrame containing student data
            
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
        
        # Handle duplicates: Group by Student Id and check email consistency
        # Keep first occurrence of each Student Id
        student_id_groups = {}
        duplicate_rows = {}  # Track rows with duplicate Student IDs
        
        for idx, row in df.iterrows():
            student_id = self._get_value(row, 'Student Id')
            if student_id:
                student_id_str = str(student_id).strip()
                if student_id_str in student_id_groups:
                    # Duplicate found
                    if student_id_str not in duplicate_rows:
                        duplicate_rows[student_id_str] = []
                    duplicate_rows[student_id_str].append(idx + 2)  # +2 for header and 1-indexed
                else:
                    student_id_groups[student_id_str] = {
                        'email': self._get_value(row, 'Email'),
                        'first_row': idx + 2
                    }
        
        # Check email consistency for duplicates
        for student_id_str, group_info in student_id_groups.items():
            if student_id_str in duplicate_rows:
                # Get all rows with this Student Id
                duplicate_indices = duplicate_rows[student_id_str]
                expected_email = group_info['email']
                
                for dup_idx in duplicate_indices:
                    dup_row_idx = dup_idx - 2  # Convert back to DataFrame index
                    if dup_row_idx < len(df):
                        dup_row = df.iloc[dup_row_idx]
                        dup_email = self._get_value(dup_row, 'Email')
                        
                        if dup_email and expected_email and str(dup_email).strip() != str(expected_email).strip():
                            self.errors.append({
                                'row': dup_idx,
                                'column': 'Email',
                                'message': f'Duplicate Student Id "{student_id_str}" found with different email. Expected "{expected_email}" but found "{dup_email}".',
                                'value': dup_email,
                                'is_relationship_error': False
                            })
        
        # Remove duplicates (keep first occurrence)
        df_deduplicated = df.drop_duplicates(subset=['Student Id'], keep='first')
        
        # Track which rows were removed
        removed_rows = set(df.index) - set(df_deduplicated.index)
        
        if removed_rows:
            for removed_idx in removed_rows:
                row_num = removed_idx + 2
                student_id = self._get_value(df.iloc[removed_idx], 'Student Id')
                self.warnings.append({
                    'row': row_num,
                    'column': 'Student Id',
                    'message': f'Duplicate Student Id "{student_id}" removed. Keeping first occurrence.',
                    'value': student_id
                })
        
        # Get Terms data for cross-validation
        terms_df = self.completed_data.get('Terms')
        
        # Build term lookup: map from user format to term code
        # User format: "Summer 2026 Term 1" -> Term Code: "Summer2026-Term1"
        term_lookup = {}
        if terms_df is not None and not terms_df.empty:
            if 'Term Code' in terms_df.columns:
                for idx, row in terms_df.iterrows():
                    term_code = self._get_value(row, 'Term Code')
                    if term_code:
                        # Generate user format from term data
                        season = self._get_value(row, 'Season')
                        term_year = self._get_value(row, 'Term Year')
                        term_number = self._get_value(row, 'Term Number')
                        
                        if season and term_year and term_number:
                            # User format: "Summer 2026 Term 1"
                            user_format = self._format_term_for_user(season, term_year, term_number)
                            term_lookup[user_format] = term_code
                            
                            # Also try alternative formats for flexibility
                            # "Summer 2026 Term1" (no space)
                            alt_format1 = f"{season} {term_year} {term_number.replace(' ', '')}"
                            term_lookup[alt_format1] = term_code
                            
                            # "Summer2026 Term 1" (no space between season and year)
                            alt_format2 = f"{season}{term_year} {term_number}"
                            term_lookup[alt_format2] = term_code
        
        # Process each row (after deduplication)
        student_ids_seen = {}  # Track Student Ids for uniqueness check
        
        for idx, row in df_deduplicated.iterrows():
            row_num = idx + 2  # +2 because Excel/CSV rows start at 1, and we have header
            row_errors = []
            row_warnings = []
            
            # Validate Start Term
            start_term = self._get_value(row, 'Start Term')
            if not start_term or pd.isna(start_term) or str(start_term).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Start Term',
                    'message': 'Start Term is mandatory and cannot be empty.',
                    'value': start_term,
                    'is_relationship_error': False
                })
            else:
                start_term_str = str(start_term).strip()
                # Validate format: should be like 202610, 202620, 202630
                if len(start_term_str) >= 6:
                    term_code = start_term_str[-2:]
                    if term_code not in self.TERM_CODE_MAPPING:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Start Term',
                            'message': f'Start Term "{start_term_str}" has invalid term code "{term_code}". Valid codes are: 10 (Summer), 20 (Fall), 30 (Spring).',
                            'value': start_term,
                            'is_relationship_error': False
                        })
                else:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Start Term',
                        'message': f'Start Term "{start_term_str}" has invalid format. Expected format: YYYYTT (e.g., 202610 for Summer 2026).',
                        'value': start_term,
                        'is_relationship_error': False
                    })
            
            # Validate G28 (optional, determines Term 1 or Term 2)
            g28 = self._get_value(row, 'G28')
            # G28 validation: W/w = Term 1, Z = Term 2, empty = Term 1 (default)
            
            # Generate Student Term column using the static method
            start_term_value = start_term if start_term and not pd.isna(start_term) else ''
            g28_value = g28 if g28 and not pd.isna(g28) else ''
            student_term = self.generate_student_term(start_term_value, g28_value)
            
            # Validate Student Term exists in Terms section
            if student_term:
                term_found = student_term in term_lookup
                if not term_found:
                    # Try alternative formats
                    # "Summer 2025 Term1" (no space)
                    alt_format1 = student_term.replace('Term ', 'Term')
                    term_found = alt_format1 in term_lookup
                    
                    if not term_found:
                        # "Summer2025 Term 1" (no space between season and year)
                        parts = student_term.split(' ')
                        if len(parts) >= 3:
                            alt_format2 = f"{parts[0]}{parts[1]} {parts[2]}"
                            term_found = alt_format2 in term_lookup
                    
                    if not term_found:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Student Term',
                            'message': f'Student Term "{student_term}" does not exist in Terms section. Please ensure the term exists.',
                            'value': student_term,
                            'is_relationship_error': True
                        })
            elif start_term and not pd.isna(start_term) and str(start_term).strip() != '':
                # Start Term is valid but we couldn't generate Student Term (shouldn't happen, but just in case)
                row_warnings.append({
                    'row': row_num,
                    'column': 'Student Term',
                    'message': 'Could not generate Student Term from Start Term and G28.',
                    'value': '',
                    'is_relationship_error': False
                })
            
            # Validate Student Id (mandatory, unique)
            student_id = self._get_value(row, 'Student Id')
            if not student_id or pd.isna(student_id) or str(student_id).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Student Id',
                    'message': 'Student Id is mandatory and cannot be empty.',
                    'value': student_id,
                    'is_relationship_error': False
                })
            else:
                student_id_str = str(student_id).strip()
                # Check for duplicate Student Id (shouldn't happen after deduplication, but check anyway)
                if student_id_str in student_ids_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Student Id',
                        'message': f'Student Id "{student_id_str}" is not unique. Already used in row {student_ids_seen[student_id_str]}.',
                        'value': student_id,
                        'is_relationship_error': False
                    })
                else:
                    student_ids_seen[student_id_str] = row_num
            
            # Validate First Name (mandatory)
            first_name = self._get_value(row, 'First Name')
            if not first_name or pd.isna(first_name) or str(first_name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'First Name',
                    'message': 'First Name is mandatory and cannot be empty.',
                    'value': first_name,
                    'is_relationship_error': False
                })
            
            # Validate Last Name (mandatory)
            last_name = self._get_value(row, 'Last Name')
            if not last_name or pd.isna(last_name) or str(last_name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Last Name',
                    'message': 'Last Name is mandatory and cannot be empty.',
                    'value': last_name,
                    'is_relationship_error': False
                })
            
            # Validate Email (optional, but if provided must be valid email format)
            email = self._get_value(row, 'Email')
            if email and not pd.isna(email) and str(email).strip() != '':
                email_str = str(email).strip()
                # Validate email format only if email is provided
                if not self._is_valid_email(email_str):
                    row_errors.append({
                        'row': row_num,
                        'column': 'Email',
                        'message': f'Email "{email_str}" is not a valid email address.',
                        'value': email,
                        'is_relationship_error': False
                    })
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # Add to validated data
            validated_row = {
                'row': row_num,
                'Start Term': start_term if start_term and not pd.isna(start_term) else '',
                'G28': g28 if g28 and not pd.isna(g28) else '',
                'Student Id': student_id if student_id and not pd.isna(student_id) else '',
                'First Name': first_name if first_name and not pd.isna(first_name) else '',
                'Last Name': last_name if last_name and not pd.isna(last_name) else '',
                'Email': email if email and not pd.isna(email) else '',
                'Student Term': student_term,  # Add generated Student Term column
                'Status': 'Valid' if not row_errors else 'Error'
            }
            self.validated_data.append(validated_row)
        
        return self.validated_data, self.errors, self.warnings
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email format using regex."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _format_term_for_user(self, season: str, term_year: str, term_number: str) -> str:
        """
        Convert term data to user format: "Summer 2026 Term 1"
        Format: {Season} {Year} {Term Number}
        """
        return f"{season} {term_year} {term_number}"
    
    @staticmethod
    def generate_student_term(start_term, g28=None) -> str:
        """
        Generate Student Term from Start Term and G28.
        
        Args:
            start_term: Start Term value (e.g., "202610" for Summer 2026)
            g28: G28 value (W/w = Term 1, Z = Term 2, empty = Term 1)
        
        Returns:
            Formatted Student Term (e.g., "Summer 2026 Term 1") or empty string if invalid
        """
        TERM_CODE_MAPPING = {
            '10': 'Summer',
            '20': 'Fall',
            '30': 'Spring'
        }
        
        # Handle None, empty string, or pandas NaN
        if not start_term or str(start_term).strip() == '' or str(start_term).lower() == 'nan':
            return ''
        
        start_term_str = str(start_term).strip()
        if len(start_term_str) < 6:
            return ''
        
        term_code_part = start_term_str[-2:]
        year_part = start_term_str[:-2]
        
        if term_code_part not in TERM_CODE_MAPPING:
            return ''
        
        season = TERM_CODE_MAPPING[term_code_part]
        
        # Determine term number from G28
        term_number = 'Term 1'  # Default
        if g28 and str(g28).strip() != '' and str(g28).lower() != 'nan':
            g28_str = str(g28).strip().upper()
            if g28_str.endswith('Z'):
                term_number = 'Term 2'
        
        # Format: "Summer 2025 Term 1"
        return f"{season} {year_part} {term_number}"
    
    def _get_value(self, row: pd.Series, column: str) -> Optional[str]:
        """Get value from row, handling case-insensitive column matching."""
        if column in row.index:
            value = row[column]
            if pd.isna(value):
                return None
            return str(value)
        return None


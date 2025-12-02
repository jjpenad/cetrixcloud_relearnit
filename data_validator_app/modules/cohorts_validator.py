"""
Cohorts validation module.
Validates cohort data according to business rules.
"""

import pandas as pd
from typing import List, Dict, Tuple, Optional
import re


class CohortsValidator:
    """Validates Cohorts data."""
    
    # Required columns
    REQUIRED_COLUMNS = ['M365 Dynamics Id', 'Cohort Name', 'Program', 'Starting Term', 
                       'Ending Term', 'Rate perCredit', 'Revenue Percentage']
    
    # Optional columns
    OPTIONAL_COLUMNS = ['Cohort Id']
    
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
        Validate the cohorts DataFrame.
        
        Args:
            df: DataFrame containing cohort data
            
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
        terms_df = self.completed_data.get('Terms')
        
        # Build lookup dictionaries
        program_codes = set()
        if programs_df is not None and not programs_df.empty:
            # Get Code column (or Name if Code doesn't exist)
            if 'Code' in programs_df.columns:
                program_codes = set(programs_df['Code'].dropna().astype(str).str.strip())
            elif 'Name' in programs_df.columns:
                program_codes = set(programs_df['Name'].dropna().astype(str).str.strip())
        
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
        
        # Process each row
        m365_ids_seen = {}  # Track M365 Dynamics Ids for uniqueness check
        cohort_ids_seen = {}  # Track Cohort Ids for uniqueness check
        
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
            
            # Validate Cohort Name (mandatory)
            cohort_name = self._get_value(row, 'Cohort Name')
            if not cohort_name or pd.isna(cohort_name) or str(cohort_name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Cohort Name',
                    'message': 'Cohort Name is mandatory and cannot be empty.',
                    'value': cohort_name,
                    'is_relationship_error': False
                })
            
            # Validate Cohort Id (optional, but must be unique if provided)
            cohort_id = self._get_value(row, 'Cohort Id')
            if cohort_id and not pd.isna(cohort_id) and str(cohort_id).strip() != '':
                cohort_id_str = str(cohort_id).strip()
                if cohort_id_str in cohort_ids_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Cohort Id',
                        'message': f'Cohort Id "{cohort_id_str}" is not unique. Already used in row {cohort_ids_seen[cohort_id_str]}.',
                        'value': cohort_id,
                        'is_relationship_error': False
                    })
                else:
                    cohort_ids_seen[cohort_id_str] = row_num
            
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
            
            # Validate Starting Term (mandatory, must reference Terms)
            starting_term = self._get_value(row, 'Starting Term')
            if not starting_term or pd.isna(starting_term) or str(starting_term).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Starting Term',
                    'message': 'Starting Term is mandatory and cannot be empty.',
                    'value': starting_term,
                    'is_relationship_error': False
                })
            else:
                starting_term_str = str(starting_term).strip()
                # Check if term exists (try user format first, then try converting to term code format)
                term_found = starting_term_str in term_lookup
                if not term_found:
                    # Try to convert user format to term code and check against actual term codes
                    term_code_from_input = self._convert_user_format_to_term_code(starting_term_str)
                    if terms_df is not None and not terms_df.empty and 'Term Code' in terms_df.columns:
                        term_codes = set(terms_df['Term Code'].dropna().astype(str).str.strip())
                        term_found = term_code_from_input in term_codes if term_code_from_input else False
                
                if not term_found:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Starting Term',
                        'message': f'Starting Term "{starting_term_str}" does not exist in Terms. Please ensure the term exists.',
                        'value': starting_term,
                        'is_relationship_error': True
                    })
            
            # Validate Ending Term (mandatory, must reference Terms)
            ending_term = self._get_value(row, 'Ending Term')
            if not ending_term or pd.isna(ending_term) or str(ending_term).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Ending Term',
                    'message': 'Ending Term is mandatory and cannot be empty.',
                    'value': ending_term,
                    'is_relationship_error': False
                })
            else:
                ending_term_str = str(ending_term).strip()
                # Check if term exists (try user format first, then try converting to term code format)
                term_found = ending_term_str in term_lookup
                if not term_found:
                    # Try to convert user format to term code and check against actual term codes
                    term_code_from_input = self._convert_user_format_to_term_code(ending_term_str)
                    if terms_df is not None and not terms_df.empty and 'Term Code' in terms_df.columns:
                        term_codes = set(terms_df['Term Code'].dropna().astype(str).str.strip())
                        term_found = term_code_from_input in term_codes if term_code_from_input else False
                
                if not term_found:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Ending Term',
                        'message': f'Ending Term "{ending_term_str}" does not exist in Terms. Please ensure the term exists.',
                        'value': ending_term,
                        'is_relationship_error': True
                    })
            
            # Validate Rate perCredit (mandatory)
            rate_per_credit = self._get_value(row, 'Rate perCredit')
            if not rate_per_credit or pd.isna(rate_per_credit) or str(rate_per_credit).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Rate perCredit',
                    'message': 'Rate perCredit is mandatory and cannot be empty.',
                    'value': rate_per_credit,
                    'is_relationship_error': False
                })
            else:
                # Try to validate it's a number
                try:
                    float(str(rate_per_credit).strip())
                except ValueError:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Rate perCredit',
                        'message': 'Rate perCredit must be a valid number.',
                        'value': rate_per_credit,
                        'is_relationship_error': False
                    })
            
            # Validate Revenue Percentage (mandatory)
            revenue_percentage = self._get_value(row, 'Revenue Percentage')
            if not revenue_percentage or pd.isna(revenue_percentage) or str(revenue_percentage).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Revenue Percentage',
                    'message': 'Revenue Percentage is mandatory and cannot be empty.',
                    'value': revenue_percentage,
                    'is_relationship_error': False
                })
            else:
                # Try to validate it's a number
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
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # Add to validated data
            validated_row = {
                'row': row_num,
                'M365 Dynamics Id': m365_id if m365_id and not pd.isna(m365_id) else '',
                'Cohort Name': cohort_name if cohort_name and not pd.isna(cohort_name) else '',
                'Cohort Id': cohort_id if cohort_id and not pd.isna(cohort_id) else '',
                'Program': program if program and not pd.isna(program) else '',
                'Starting Term': starting_term if starting_term and not pd.isna(starting_term) else '',
                'Ending Term': ending_term if ending_term and not pd.isna(ending_term) else '',
                'Rate perCredit': rate_per_credit if rate_per_credit and not pd.isna(rate_per_credit) else '',
                'Revenue Percentage': revenue_percentage if revenue_percentage and not pd.isna(revenue_percentage) else '',
                'Status': 'Valid' if not row_errors else 'Error'
            }
            self.validated_data.append(validated_row)
        
        return self.validated_data, self.errors, self.warnings
    
    def _format_term_for_user(self, season: str, term_year: str, term_number: str) -> str:
        """
        Convert term data to user format: "Summer 2026 Term 1"
        Format: {Season} {Year} {Term Number}
        """
        return f"{season} {term_year} {term_number}"
    
    def _convert_user_format_to_term_code(self, user_input: str) -> Optional[str]:
        """
        Convert user format to term code format.
        User format: "Summer 2026 Term 1" -> Term Code: "Summer2026-Term1"
        Also handles: "Summer 2026 Term1", "Summer2026 Term 1", etc.
        
        Returns None if conversion fails.
        """
        if not user_input:
            return None
        
        # Try to parse: "Season Year Term Number"
        # Pattern: (Season) (Year) (Term Number)
        pattern = r'(\w+)\s*(\d{4})\s*(Term\s*(\d+)|Term\s*(\d+))'
        match = re.match(pattern, user_input.strip(), re.IGNORECASE)
        
        if match:
            season = match.group(1)
            year = match.group(2)
            # Get term number (could be from group 4 or 5)
            term_num = match.group(4) or match.group(5)
            
            if season and year and term_num:
                # Format: {Season}{Year}-Term{Number}
                return f"{season}{year}-Term{term_num}"
        
        # If it's already in term code format, return as is
        if '-' in user_input and 'Term' in user_input:
            return user_input.strip()
        
        return None
    
    def _get_value(self, row: pd.Series, column: str) -> Optional[str]:
        """Get value from row, handling case-insensitive column matching."""
        if column in row.index:
            value = row[column]
            if pd.isna(value):
                return None
            return str(value)
        return None


"""
Programs validation module.
Validates program data according to business rules.
"""

import pandas as pd
from typing import List, Dict, Tuple, Optional


class ProgramsValidator:
    """Validates Programs data."""
    
    # Required columns
    REQUIRED_COLUMNS = ['M365 Dynamics Id', 'Name', 'Degree Type', 'University']
    
    # Optional columns
    OPTIONAL_COLUMNS = ['Code']
    
    # Valid values
    VALID_DEGREE_TYPES = ['Bachelors', 'Doctoral', 'Masters']
    VALID_UNIVERSITIES = ['Concordia St. Paul', 'Concordia University of Chicago', 'Valparaiso University']
    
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
        Validate the programs DataFrame.
        
        Args:
            df: DataFrame containing program data
            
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
                'value': ''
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
                'value': ''
            })
            return [], self.errors, []
        
        # Process each row
        codes_seen = {}  # Track codes for uniqueness check
        m365_ids_seen = {}  # Track M365 Dynamics Ids for uniqueness check
        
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
                    'value': m365_id
                })
            else:
                # Check for duplicate M365 Dynamics Id
                m365_id_str = str(m365_id).strip()
                if m365_id_str in m365_ids_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'M365 Dynamics Id',
                        'message': f'M365 Dynamics Id "{m365_id_str}" is not unique. Already used in row {m365_ids_seen[m365_id_str]}.',
                        'value': m365_id
                    })
                else:
                    m365_ids_seen[m365_id_str] = row_num
            
            # Validate Name (mandatory)
            name = self._get_value(row, 'Name')
            if not name or pd.isna(name) or str(name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Name',
                    'message': 'Name is mandatory and cannot be empty.',
                    'value': name
                })
            
            # Validate Degree Type (mandatory)
            degree_type = self._get_value(row, 'Degree Type')
            if not degree_type or pd.isna(degree_type) or str(degree_type).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Degree Type',
                    'message': 'Degree Type is mandatory and cannot be empty.',
                    'value': degree_type
                })
            else:
                # Validate Degree Type is one of the allowed values
                degree_type_str = str(degree_type).strip()
                if degree_type_str not in self.VALID_DEGREE_TYPES:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Degree Type',
                        'message': f'Degree Type must be one of: {", ".join(self.VALID_DEGREE_TYPES)}.',
                        'value': degree_type
                    })
            
            # Validate University (mandatory)
            university = self._get_value(row, 'University')
            if not university or pd.isna(university) or str(university).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'University',
                    'message': 'University is mandatory and cannot be empty.',
                    'value': university
                })
            else:
                # Validate University is one of the allowed values
                university_str = str(university).strip()
                if university_str not in self.VALID_UNIVERSITIES:
                    row_errors.append({
                        'row': row_num,
                        'column': 'University',
                        'message': f'University must be one of: {", ".join(self.VALID_UNIVERSITIES)}.',
                        'value': university
                    })
            
            # Handle Code (optional - if not provided, use Name)
            code = self._get_value(row, 'Code')
            if not code or pd.isna(code) or str(code).strip() == '':
                # Use Name as Code if Code is not provided
                if name and not pd.isna(name):
                    code = str(name).strip()
                    row_warnings.append({
                        'row': row_num,
                        'column': 'Code',
                        'message': 'Code not provided. Using Name as Code.',
                        'value': code
                    })
                else:
                    code = ''
            
            # Check for duplicate codes
            code_str = str(code).strip() if code else ''
            if code_str:
                if code_str in codes_seen:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Code',
                        'message': f'Code "{code_str}" is not unique. Already used in row {codes_seen[code_str]}.',
                        'value': code
                    })
                else:
                    codes_seen[code_str] = row_num
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # Add to validated data
            validated_row = {
                'row': row_num,
                'M365 Dynamics Id': m365_id if m365_id and not pd.isna(m365_id) else '',
                'Code': code_str,
                'Name': name if name and not pd.isna(name) else '',
                'Degree Type': degree_type if degree_type and not pd.isna(degree_type) else '',
                'University': university if university and not pd.isna(university) else '',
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


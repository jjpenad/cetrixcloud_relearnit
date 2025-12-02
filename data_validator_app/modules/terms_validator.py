"""
Terms validation module.
Validates term data according to business rules.
"""

import pandas as pd
from datetime import datetime
from typing import List, Dict, Tuple, Optional


class TermsValidator:
    """Validates Terms data."""
    
    # Required columns
    REQUIRED_COLUMNS = ['Term Name', 'Term Number', 'Week']
    
    # Optional columns
    OPTIONAL_COLUMNS = ['Term Code', 'Is Default Term', 'Term Year', 'Season', 
                        'Term Order', 'Start Date', 'End Date']
    
    # Valid seasons
    VALID_SEASONS = ['Spring', 'Winter', 'Fall', 'Summer']
    
    # Valid term numbers
    VALID_TERM_NUMBERS = ['Term 1', 'Term 2']
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.validated_data = []
    
    def validate(self, df: pd.DataFrame) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Validate the terms DataFrame.
        
        Args:
            df: DataFrame containing term data
            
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
        
        # Normalize column names (strip whitespace, handle case variations)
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
        
        # Validate each row
        for idx, row in df.iterrows():
            row_num = idx + 2  # +2 because Excel/CSV rows start at 1, and we have header
            row_errors = []
            row_warnings = []
            
            # Validate Term Name (mandatory)
            term_name = self._get_value(row, 'Term Name')
            if not term_name or pd.isna(term_name) or str(term_name).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Term Name',
                    'message': 'Term Name is mandatory and cannot be empty.',
                    'value': term_name
                })
            
            # Validate Term Number (mandatory)
            term_number = self._get_value(row, 'Term Number')
            if not term_number or pd.isna(term_number) or str(term_number).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Term Number',
                    'message': 'Term Number is mandatory and cannot be empty.',
                    'value': term_number
                })
            elif str(term_number).strip() not in self.VALID_TERM_NUMBERS:
                row_errors.append({
                    'row': row_num,
                    'column': 'Term Number',
                    'message': f'Term Number must be one of: {", ".join(self.VALID_TERM_NUMBERS)}',
                    'value': term_number
                })
            
            # Validate Week (mandatory)
            week = self._get_value(row, 'Week')
            if not week or pd.isna(week) or str(week).strip() == '':
                row_errors.append({
                    'row': row_num,
                    'column': 'Week',
                    'message': 'Week is mandatory and cannot be empty.',
                    'value': week
                })
            else:
                # Try to convert to integer
                try:
                    week_int = int(float(str(week).strip()))
                    if week_int < 1:
                        row_errors.append({
                            'row': row_num,
                            'column': 'Week',
                            'message': 'Week must be a positive integer.',
                            'value': week
                        })
                except (ValueError, TypeError):
                    row_errors.append({
                        'row': row_num,
                        'column': 'Week',
                        'message': 'Week must be a valid number.',
                        'value': week
                    })
            
            # Validate Season (optional, but if provided must be valid)
            season = self._get_value(row, 'Season')
            if season and not pd.isna(season) and str(season).strip() != '':
                season_str = str(season).strip()
                if season_str not in self.VALID_SEASONS:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Season',
                        'message': f'Season must be one of: {", ".join(self.VALID_SEASONS)}',
                        'value': season
                    })
            
            # Validate Term Code (optional, but if not provided, generate warning)
            term_code = self._get_value(row, 'Term Code')
            if not term_code or pd.isna(term_code) or str(term_code).strip() == '':
                row_warnings.append({
                    'row': row_num,
                    'column': 'Term Code',
                    'message': 'Term Code is not provided. It will need to be generated.',
                    'value': ''
                })
            
            # Validate Is Default Term (optional)
            is_default = self._get_value(row, 'Is Default Term')
            if is_default and not pd.isna(is_default) and str(is_default).strip() != '':
                is_default_str = str(is_default).strip().lower()
                if is_default_str not in ['yes', 'no', 'true', 'false', '1', '0', 'y', 'n']:
                    row_warnings.append({
                        'row': row_num,
                        'column': 'Is Default Term',
                        'message': 'Is Default Term should be Yes/No, True/False, or 1/0.',
                        'value': is_default
                    })
            
            # Validate Term Year (optional)
            term_year = self._get_value(row, 'Term Year')
            if term_year and not pd.isna(term_year) and str(term_year).strip() != '':
                try:
                    year_int = int(float(str(term_year).strip()))
                    current_year = datetime.now().year
                    if year_int < 2000 or year_int > current_year + 10:
                        row_warnings.append({
                            'row': row_num,
                            'column': 'Term Year',
                            'message': f'Term Year seems unusual: {year_int}',
                            'value': term_year
                        })
                except (ValueError, TypeError):
                    row_warnings.append({
                        'row': row_num,
                        'column': 'Term Year',
                        'message': 'Term Year should be a valid year number.',
                        'value': term_year
                    })
            
            # Validate Term Order (optional)
            term_order = self._get_value(row, 'Term Order')
            if term_order and not pd.isna(term_order) and str(term_order).strip() != '':
                try:
                    order_int = int(float(str(term_order).strip()))
                    if order_int < 1:
                        row_warnings.append({
                            'row': row_num,
                            'column': 'Term Order',
                            'message': 'Term Order should be a positive integer.',
                            'value': term_order
                        })
                except (ValueError, TypeError):
                    row_warnings.append({
                        'row': row_num,
                        'column': 'Term Order',
                        'message': 'Term Order should be a valid number.',
                        'value': term_order
                    })
            
            # Validate Start Date (optional, but format must be correct if provided)
            start_date = self._get_value(row, 'Start Date')
            start_date_obj = None
            if start_date and not pd.isna(start_date) and str(start_date).strip() != '':
                start_date_obj = self._parse_date(str(start_date).strip(), row_num, 'Start Date')
                if start_date_obj is None:
                    row_errors.append({
                        'row': row_num,
                        'column': 'Start Date',
                        'message': 'Start Date must be in format dd/mm/yyyy.',
                        'value': start_date
                    })
            
            # Validate End Date (optional, but format must be correct if provided)
            end_date = self._get_value(row, 'End Date')
            end_date_obj = None
            if end_date and not pd.isna(end_date) and str(end_date).strip() != '':
                end_date_obj = self._parse_date(str(end_date).strip(), row_num, 'End Date')
                if end_date_obj is None:
                    row_errors.append({
                        'row': row_num,
                        'column': 'End Date',
                        'message': 'End Date must be in format dd/mm/yyyy.',
                        'value': end_date
                    })
            
            # Validate date range (End Date should be after Start Date)
            if start_date_obj and end_date_obj:
                if end_date_obj < start_date_obj:
                    row_errors.append({
                        'row': row_num,
                        'column': 'End Date',
                        'message': 'End Date must be after Start Date.',
                        'value': end_date
                    })
            
            # Collect errors and warnings for this row
            self.errors.extend(row_errors)
            self.warnings.extend(row_warnings)
            
            # If no errors, add to validated data
            if not row_errors:
                validated_row = {
                    'row': row_num,
                    'Term Name': term_name,
                    'Term Code': term_code if term_code and not pd.isna(term_code) else '',
                    'Is Default Term': is_default if is_default and not pd.isna(is_default) else '',
                    'Term Year': term_year if term_year and not pd.isna(term_year) else '',
                    'Season': season if season and not pd.isna(season) else '',
                    'Term Number': term_number,
                    'Week': week,
                    'Term Order': term_order if term_order and not pd.isna(term_order) else '',
                    'Start Date': start_date if start_date and not pd.isna(start_date) else '',
                    'End Date': end_date if end_date and not pd.isna(end_date) else '',
                    'Status': 'Valid'
                }
                self.validated_data.append(validated_row)
            else:
                # Add row with errors
                validated_row = {
                    'row': row_num,
                    'Term Name': term_name if term_name else '',
                    'Term Code': term_code if term_code and not pd.isna(term_code) else '',
                    'Is Default Term': is_default if is_default and not pd.isna(is_default) else '',
                    'Term Year': term_year if term_year and not pd.isna(term_year) else '',
                    'Season': season if season and not pd.isna(season) else '',
                    'Term Number': term_number if term_number else '',
                    'Week': week if week else '',
                    'Term Order': term_order if term_order and not pd.isna(term_order) else '',
                    'Start Date': start_date if start_date and not pd.isna(start_date) else '',
                    'End Date': end_date if end_date and not pd.isna(end_date) else '',
                    'Status': 'Error'
                }
                self.validated_data.append(validated_row)
        
        # Check for date overlaps within the same year
        overlap_errors = self._check_date_overlaps()
        self.errors.extend(overlap_errors)
        
        return self.validated_data, self.errors, self.warnings
    
    def _get_value(self, row: pd.Series, column: str) -> Optional[str]:
        """Get value from row, handling case-insensitive column matching."""
        if column in row.index:
            value = row[column]
            if pd.isna(value):
                return None
            return str(value)
        return None
    
    def _parse_date(self, date_str: str, row_num: int, column: str) -> Optional[datetime]:
        """
        Parse date string in dd/mm/yyyy format.
        
        Args:
            date_str: Date string to parse
            row_num: Row number for error reporting
            column: Column name for error reporting
            
        Returns:
            datetime object or None if parsing fails
        """
        # Try dd/mm/yyyy format
        date_formats = ['%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y']
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # If direct parsing fails, try pandas parsing (handles Excel date formats)
        try:
            # Try to parse as Excel date number
            if date_str.replace('.', '').replace('-', '').isdigit():
                # Might be Excel serial date
                return pd.to_datetime(float(date_str), origin='1899-12-30', unit='D')
            else:
                # Try pandas flexible parsing
                parsed = pd.to_datetime(date_str, dayfirst=True)
                return parsed.to_pydatetime()
        except:
            return None
    
    def _check_date_overlaps(self) -> List[Dict]:
        """
        Check for date overlaps between terms in the same year.
        
        Returns:
            List of error dictionaries
        """
        overlap_errors = []
        
        # Group validated data by year
        terms_by_year = {}
        for term in self.validated_data:
            if term.get('Status') != 'Valid':
                continue
            
            year = term.get('Term Year', '')
            if not year or year == '':
                # If no year, try to extract from dates
                start_date_str = term.get('Start Date', '')
                if start_date_str:
                    start_date = self._parse_date(start_date_str, 0, 'Start Date')
                    if start_date:
                        year = str(start_date.year)
            
            if year:
                if year not in terms_by_year:
                    terms_by_year[year] = []
                terms_by_year[year].append(term)
        
        # Check overlaps within each year
        for year, terms in terms_by_year.items():
            # Only check terms that have both start and end dates
            terms_with_dates = []
            for term in terms:
                start_date_str = term.get('Start Date', '')
                end_date_str = term.get('End Date', '')
                
                if start_date_str and end_date_str:
                    start_date = self._parse_date(start_date_str, 0, 'Start Date')
                    end_date = self._parse_date(end_date_str, 0, 'End Date')
                    
                    if start_date and end_date:
                        terms_with_dates.append({
                            'term': term,
                            'start': start_date,
                            'end': end_date
                        })
            
            # Check for overlaps
            for i, term1 in enumerate(terms_with_dates):
                for j, term2 in enumerate(terms_with_dates):
                    if i >= j:
                        continue
                    
                    # Check if date ranges overlap
                    if (term1['start'] <= term2['end'] and term1['end'] >= term2['start']):
                        overlap_errors.append({
                            'row': term1['term']['row'],
                            'column': 'Start Date / End Date',
                            'message': f"Date range overlaps with row {term2['term']['row']} (Term: {term2['term'].get('Term Name', 'N/A')})",
                            'value': f"{term1['term'].get('Start Date', '')} - {term1['term'].get('End Date', '')}"
                        })
        
        return overlap_errors


"""
File handling utilities for CSV and Excel file operations.
"""

import pandas as pd
import os
from typing import List, Dict, Optional, Tuple
from pathlib import Path


class FileHandler:
    """Handles reading and writing CSV/Excel files."""
    
    @staticmethod
    def read_file(file_path: str) -> Tuple[pd.DataFrame, Optional[str]]:
        """
        Read a CSV or Excel file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Tuple of (DataFrame, error_message)
        """
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.csv':
                # Try different encodings for CSV
                encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
                df = None
                error = None
                
                for encoding in encodings:
                    try:
                        df = pd.read_csv(file_path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if df is None:
                    return None, "Could not read CSV file. Unsupported encoding."
                    
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                return None, f"Unsupported file format: {file_ext}. Please use CSV or Excel files."
            
            # Remove completely empty rows
            df = df.dropna(how='all')
            
            # Strip whitespace from string columns (handle mixed types safely)
            for col in df.columns:
                if df[col].dtype == "object":
                    # Only strip string values, preserve other types
                    df[col] = df[col].apply(
                        lambda x: x.strip() if isinstance(x, str) else x
                    )
            
            return df, None
            
        except Exception as e:
            return None, f"Error reading file: {str(e)}"
    
    @staticmethod
    def write_csv(data: List[Dict], output_path: str) -> Optional[str]:
        """
        Write data to a CSV file.
        
        Args:
            data: List of dictionaries containing the data
            output_path: Path where to save the CSV file
            
        Returns:
            Error message if any, None otherwise
        """
        try:
            if not data:
                return "No data to write."
            
            df = pd.DataFrame(data)
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            return None
            
        except Exception as e:
            return f"Error writing CSV file: {str(e)}"
    
    @staticmethod
    def validate_file_extension(file_path: str) -> bool:
        """
        Validate if the file has a supported extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if extension is supported, False otherwise
        """
        supported_extensions = ['.csv', '.xlsx', '.xls']
        file_ext = Path(file_path).suffix.lower()
        return file_ext in supported_extensions


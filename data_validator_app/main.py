"""
Main application for Data Validator Tool.
Desktop application with sidebar navigation and file validation.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from pathlib import Path
import sys
import pandas as pd

# Add the parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.file_handler import FileHandler
from modules.terms_validator import TermsValidator
from config.section_config import get_section_config


class DataValidatorApp:
    """Main application class."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Data Validator Tool")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        # Application state
        self.current_section = "Terms"
        self.uploaded_file_path = None
        self.validation_results = None
        
        # Section completion status
        self.section_status = {
            "Terms": False,
            "Programs": False,
            "Cohorts": False,
            "Courses": False
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Main container
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar
        self.setup_sidebar(main_container)
        
        # Main content area
        self.setup_content_area(main_container)
    
    def setup_sidebar(self, parent):
        """Setup the left sidebar with navigation."""
        sidebar = tk.Frame(parent, bg='#2c3e50', width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        sidebar.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            sidebar,
            text="Data Validator",
            font=('Arial', 18, 'bold'),
            bg='#2c3e50',
            fg='white',
            pady=20
        )
        title_label.pack()
        
        # Separator
        separator = tk.Frame(sidebar, bg='#34495e', height=2)
        separator.pack(fill=tk.X, padx=20, pady=10)
        
        # Navigation buttons
        self.section_buttons = {}
        sections = ["Terms", "Programs", "Cohorts", "Courses"]
        
        for section in sections:
            btn_frame = tk.Frame(sidebar, bg='#2c3e50')
            btn_frame.pack(fill=tk.X, padx=10, pady=5)
            
            # Status indicator
            status_frame = tk.Frame(btn_frame, bg='#2c3e50', width=20)
            status_frame.pack(side=tk.LEFT, padx=(0, 10))
            status_frame.pack_propagate(False)
            
            status_indicator = tk.Label(
                status_frame,
                text="○",
                font=('Arial', 12),
                bg='#2c3e50',
                fg='#95a5a6',
                width=2
            )
            status_indicator.pack()
            
            # Button
            btn = tk.Button(
                btn_frame,
                text=section,
                font=('Arial', 11),
                bg='#34495e',
                fg='white',
                activebackground='#3498db',
                activeforeground='white',
                relief=tk.FLAT,
                padx=20,
                pady=10,
                anchor='w',
                command=lambda s=section: self.switch_section(s)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.section_buttons[section] = {
                'button': btn,
                'status': status_indicator
            }
        
        # Spacer
        tk.Frame(sidebar, bg='#2c3e50').pack(fill=tk.BOTH, expand=True)
        
        # Footer
        footer = tk.Label(
            sidebar,
            text="Complete sections in order",
            font=('Arial', 9),
            bg='#2c3e50',
            fg='#95a5a6',
            pady=10
        )
        footer.pack(side=tk.BOTTOM)
    
    def setup_content_area(self, parent):
        """Setup the main content area."""
        content_frame = tk.Frame(parent, bg='white')
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Content container with padding
        self.content_container = tk.Frame(content_frame, bg='white')
        self.content_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Show Terms section by default
        self.show_section_ui("Terms")
        self.setup_terms_section()
    
    def switch_section(self, section):
        """Switch to a different section."""
        # Check if previous sections are completed
        sections_order = ["Terms", "Programs", "Cohorts", "Courses"]
        current_index = sections_order.index(section)
        
        # Check if all previous sections are completed
        for i in range(current_index):
            if not self.section_status[sections_order[i]]:
                messagebox.showwarning(
                    "Section Locked",
                    f"Please complete '{sections_order[i]}' section before proceeding to '{section}'."
                )
                return
        
        self.current_section = section
        self.clear_content()
        
        # Use generic section UI
        self.show_section_ui(section)
        
        # Section-specific setup
        if section == "Terms":
            self.setup_terms_section()
        elif section == "Programs":
            self.setup_programs_section()
        elif section == "Cohorts":
            self.setup_cohorts_section()
        elif section == "Courses":
            self.setup_courses_section()
        
        # Update button styles
        self.update_section_buttons()
    
    def clear_content(self):
        """Clear the content area."""
        for widget in self.content_container.winfo_children():
            widget.destroy()
    
    def update_section_buttons(self):
        """Update the appearance of section buttons based on status."""
        for section, widgets in self.section_buttons.items():
            if section == self.current_section:
                widgets['button'].config(bg='#3498db', fg='white')
            elif self.section_status[section]:
                widgets['button'].config(bg='#27ae60', fg='white')
                widgets['status'].config(text="✓", fg='#27ae60')
            else:
                widgets['button'].config(bg='#34495e', fg='white')
                widgets['status'].config(text="○", fg='#95a5a6')
    
    def show_section_ui(self, section_name: str):
        """Display a validation section UI (generic method)."""
        config = get_section_config(section_name)
        if not config:
            return
        
        # Title
        title = tk.Label(
            self.content_container,
            text=config.display_name,
            font=('Arial', 24, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        title.pack(pady=(0, 10))
        
        # Description
        desc = tk.Label(
            self.content_container,
            text=config.description,
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d',
            wraplength=800
        )
        desc.pack(pady=(0, 30))
    
    def setup_terms_section(self):
        """Setup Terms section specific components."""
        # File upload section
        upload_frame = tk.Frame(self.content_container, bg='white')
        upload_frame.pack(fill=tk.X, pady=20)
        
        self.file_label = tk.Label(
            upload_frame,
            text="No file selected",
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d'
        )
        self.file_label.pack(side=tk.LEFT, padx=(0, 20))
        
        upload_btn = tk.Button(
            upload_frame,
            text="Browse Files",
            font=('Arial', 11),
            bg='#3498db',
            fg='white',
            activebackground='#2980b9',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.upload_file
        )
        upload_btn.pack(side=tk.LEFT)
        
        # Validation button
        validate_btn = tk.Button(
            upload_frame,
            text="Validate Data",
            font=('Arial', 11),
            bg='#27ae60',
            fg='white',
            activebackground='#229954',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.validate_data,
            state=tk.DISABLED
        )
        validate_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        self.validate_btn = validate_btn
        
        # Create a paned window for resizable preview and errors sections
        self.main_paned = ttk.PanedWindow(
            self.content_container, 
            orient=tk.VERTICAL
        )
        self.main_paned.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        # Optimize treeviews for smoother dragging
        # Treeviews can cause lag during resize, so we'll configure them for better performance
        
        # Top pane: Preview section
        preview_pane = tk.Frame(self.main_paned, bg='white')
        preview_pane_id = self.main_paned.add(preview_pane, weight=3)  # Give more weight to preview initially
        
        # Preview label
        preview_label_frame = tk.Frame(preview_pane, bg='white')
        preview_label_frame.pack(fill=tk.X, pady=(0, 10))
        
        preview_label = tk.Label(
            preview_label_frame,
            text="Data Preview",
            font=('Arial', 14, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        preview_label.pack(side=tk.LEFT)
        
        # Preview count label
        self.preview_count_label = tk.Label(
            preview_label_frame,
            text="",
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d'
        )
        self.preview_count_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Preview table frame
        preview_table_frame = tk.Frame(preview_pane, bg='white', relief=tk.SUNKEN, bd=1)
        preview_table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Preview scrollbars
        preview_v_scroll = tk.Scrollbar(preview_table_frame, orient=tk.VERTICAL)
        preview_h_scroll = tk.Scrollbar(preview_table_frame, orient=tk.HORIZONTAL)
        preview_v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        preview_h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Preview treeview - optimized for smoother dragging
        self.preview_tree = ttk.Treeview(
            preview_table_frame,
            yscrollcommand=preview_v_scroll.set,
            xscrollcommand=preview_h_scroll.set,
            takefocus=0  # Reduce focus updates during drag for smoother performance
        )
        preview_v_scroll.config(command=self.preview_tree.yview)
        preview_h_scroll.config(command=self.preview_tree.xview)
        
        self.preview_tree.pack(fill=tk.BOTH, expand=True)
        
        # Bottom pane: Errors/Warnings section
        self.errors_warnings_pane = tk.Frame(self.main_paned, bg='white')
        # Don't add to paned window initially - will be added when expanded
        
        # Collapsible header
        collapse_header = tk.Frame(self.errors_warnings_pane, bg='#ecf0f1', relief=tk.RAISED, bd=1)
        collapse_header.pack(fill=tk.X)
        
        collapse_btn_frame = tk.Frame(collapse_header, bg='#ecf0f1')
        collapse_btn_frame.pack(fill=tk.X)
        
        self.collapse_btn = tk.Button(
            collapse_btn_frame,
            text="▶ Errors & Warnings",
            font=('Arial', 11, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50',
            activebackground='#bdc3c7',
            activeforeground='#2c3e50',
            relief=tk.FLAT,
            anchor='w',
            padx=15,
            pady=8,
            command=self.toggle_errors_warnings
        )
        self.collapse_btn.pack(fill=tk.X)
        
        # Errors/Warnings container
        self.errors_warnings_container = tk.Frame(self.errors_warnings_pane, bg='white')
        self.errors_warnings_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create notebook for tabs
        self.results_notebook = ttk.Notebook(self.errors_warnings_container)
        self.results_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Errors tab
        errors_frame = tk.Frame(self.results_notebook, bg='white')
        self.results_notebook.add(errors_frame, text="Errors")
        
        # Errors treeview
        errors_scroll = tk.Scrollbar(errors_frame)
        errors_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.errors_tree = ttk.Treeview(
            errors_frame,
            columns=('Row', 'Column', 'Message', 'Value'),
            show='headings',
            yscrollcommand=errors_scroll.set,
            takefocus=0  # Reduce focus updates during drag
        )
        errors_scroll.config(command=self.errors_tree.yview)
        
        self.errors_tree.heading('Row', text='Row')
        self.errors_tree.heading('Column', text='Column')
        self.errors_tree.heading('Message', text='Message')
        self.errors_tree.heading('Value', text='Value')
        
        self.errors_tree.column('Row', width=80)
        self.errors_tree.column('Column', width=150)
        self.errors_tree.column('Message', width=400)
        self.errors_tree.column('Value', width=200)
        
        self.errors_tree.pack(fill=tk.BOTH, expand=True)
        
        # Warnings tab
        warnings_frame = tk.Frame(self.results_notebook, bg='white')
        self.results_notebook.add(warnings_frame, text="Warnings")
        
        warnings_scroll = tk.Scrollbar(warnings_frame)
        warnings_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.warnings_tree = ttk.Treeview(
            warnings_frame,
            columns=('Row', 'Column', 'Message', 'Value'),
            show='headings',
            yscrollcommand=warnings_scroll.set,
            takefocus=0  # Reduce focus updates during drag
        )
        warnings_scroll.config(command=self.warnings_tree.yview)
        
        self.warnings_tree.heading('Row', text='Row')
        self.warnings_tree.heading('Column', text='Column')
        self.warnings_tree.heading('Message', text='Message')
        self.warnings_tree.heading('Value', text='Value')
        
        self.warnings_tree.column('Row', width=80)
        self.warnings_tree.column('Column', width=150)
        self.warnings_tree.column('Message', width=400)
        self.warnings_tree.column('Value', width=200)
        
        self.warnings_tree.pack(fill=tk.BOTH, expand=True)
        
        # Generate button
        generate_frame = tk.Frame(self.content_container, bg='white')
        generate_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.generate_btn = tk.Button(
            generate_frame,
            text="Generate Output CSV",
            font=('Arial', 12, 'bold'),
            bg='#e67e22',
            fg='white',
            activebackground='#d35400',
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=12,
            command=self.generate_output_csv,
            state=tk.DISABLED
        )
        self.generate_btn.pack(side=tk.RIGHT)
        
        # Store reference to uploaded dataframe
        self.uploaded_df = None
        self.column_mapping = None  # Store column mapping from user file to standard columns
        
        # Initialize errors/warnings pane tracking
        self.errors_warnings_pane_id = None
        self.errors_warnings_expanded = False
    
    def setup_programs_section(self):
        """Setup Programs section specific components (placeholder)."""
        placeholder = tk.Label(
            self.content_container,
            text="This section will be implemented next.",
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d'
        )
        placeholder.pack(pady=50)
    
    def setup_cohorts_section(self):
        """Setup Cohorts section specific components (placeholder)."""
        placeholder = tk.Label(
            self.content_container,
            text="This section will be implemented next.",
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d'
        )
        placeholder.pack(pady=50)
    
    def setup_courses_section(self):
        """Setup Courses section specific components (placeholder)."""
        placeholder = tk.Label(
            self.content_container,
            text="This section will be implemented next.",
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d'
        )
        placeholder.pack(pady=50)
    
    def upload_file(self):
        """Handle file upload."""
        config = get_section_config(self.current_section)
        if not config:
            return
        
        file_path = filedialog.askopenfilename(
            title=f"Select {config.display_name} File",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            if FileHandler.validate_file_extension(file_path):
                self.uploaded_file_path = file_path
                filename = os.path.basename(file_path)
                self.file_label.config(text=f"Selected: {filename}", fg='#27ae60')
                self.validate_btn.config(state=tk.NORMAL)
                
                # Read file
                df, error = FileHandler.read_file(file_path)
                
                if error:
                    messagebox.showerror("File Error", error)
                    return
                
                # Show column mapping dialog
                mapping = self.show_column_mapping_dialog(df.columns.tolist(), self.current_section)
                
                if mapping is None:
                    # User cancelled
                    return
                
                # Store mapping
                self.column_mapping = mapping
                
                # Apply mapping to dataframe
                df_mapped = self.apply_column_mapping(df, mapping)
                
                # Store mapped dataframe
                self.uploaded_df = df_mapped
                
                # Show preview
                self.show_data_preview(df_mapped)
            else:
                messagebox.showerror(
                    "Invalid File",
                    "Please select a CSV or Excel file."
                )
    
    def toggle_errors_warnings(self):
        """Toggle the errors/warnings section visibility."""
        if self.errors_warnings_expanded:
            # Collapse - remove from paned window
            if self.errors_warnings_pane_id is not None:
                self.main_paned.forget(self.errors_warnings_pane_id)
                self.errors_warnings_pane_id = None
            # Get current button text and update arrow
            current_text = self.collapse_btn.cget('text')
            if '▼' in current_text:
                new_text = current_text.replace('▼', '▶')
            else:
                new_text = "▶ Errors & Warnings"
            self.collapse_btn.config(text=new_text)
            self.errors_warnings_expanded = False
        else:
            # Expand - add to paned window
            if self.errors_warnings_pane_id is None:
                self.errors_warnings_pane_id = self.main_paned.add(
                    self.errors_warnings_pane, 
                    weight=1  # Give less weight so preview takes more space initially
                )
            # Get current button text and update arrow
            current_text = self.collapse_btn.cget('text')
            if '▶' in current_text:
                new_text = current_text.replace('▶', '▼')
            else:
                new_text = "▼ Errors & Warnings"
            self.collapse_btn.config(text=new_text)
            self.errors_warnings_expanded = True
    
    def show_data_preview(self, df):
        """Display data preview in the preview table."""
        # Clear existing items
        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)
        
        # Clear existing columns
        columns = list(self.preview_tree['columns'])
        for col in columns:
            self.preview_tree.heading(col, text='')
            self.preview_tree.column(col, width=0)
        
        if df is None or df.empty:
            self.preview_count_label.config(text="(No data)")
            return
        
        # Set columns
        columns = list(df.columns)
        self.preview_tree['columns'] = columns
        self.preview_tree['show'] = 'headings'
        
        # Configure column headings and widths
        for col in columns:
            self.preview_tree.heading(col, text=col)
            # Set reasonable column width (adjust based on content)
            self.preview_tree.column(col, width=120, minwidth=80)
        
        # Insert data (limit to first 100 rows for performance)
        max_preview_rows = 100
        preview_df = df.head(max_preview_rows)
        
        for idx, row in preview_df.iterrows():
            values = [str(val) if pd.notna(val) else '' for val in row]
            self.preview_tree.insert('', tk.END, values=values)
        
        # Update count label
        total_rows = len(df)
        if total_rows > max_preview_rows:
            self.preview_count_label.config(
                text=f"({total_rows} rows total, showing first {max_preview_rows})"
            )
        else:
            self.preview_count_label.config(text=f"({total_rows} rows)")
    
    def validate_data(self):
        """Validate the uploaded file (generic method)."""
        if not self.uploaded_file_path:
            messagebox.showwarning("No File", "Please upload a file first.")
            return
        
        # Use stored dataframe or read file
        if self.uploaded_df is not None:
            df = self.uploaded_df
        else:
            df, error = FileHandler.read_file(self.uploaded_file_path)
            if error:
                messagebox.showerror("File Error", error)
                return
        
        # Get validator for current section
        validator = self.get_validator_for_section(self.current_section)
        if not validator:
            messagebox.showerror("Error", f"No validator available for {self.current_section} section.")
            return
        
        # Validate data
        validated_data, errors, warnings = validator.validate(df)
        
        self.validation_results = {
            'data': validated_data,
            'errors': errors,
            'warnings': warnings
        }
        
        # Display results in the Errors/Warnings section
        self.display_validation_results(errors, warnings)
        
        # Update section status and buttons
        total_rows = len(validated_data)
        error_count = len(errors)
        warning_count = len(warnings)
        valid_count = sum(1 for item in validated_data if item.get('Status') == 'Valid')
        
        # Always expand errors/warnings section to show results
        if not self.errors_warnings_expanded:
            self.toggle_errors_warnings()
        
        # Update the collapse button text to show counts (after expanding)
        if error_count > 0 or warning_count > 0:
            self.collapse_btn.config(
                text=f"▼ Errors & Warnings ({error_count} errors, {warning_count} warnings)"
            )
        else:
            self.collapse_btn.config(text="▼ Errors & Warnings (No issues found)")
        
        # Enable generate button if there are results
        if validated_data:
            self.generate_btn.config(state=tk.NORMAL)
        
        # Update section status if no errors
        if error_count == 0:
            self.section_status[self.current_section] = True
            self.update_section_buttons()
    
    def display_validation_results(self, errors, warnings):
        """Display validation results in the treeviews."""
        # Clear existing items
        for item in self.errors_tree.get_children():
            self.errors_tree.delete(item)
        
        for item in self.warnings_tree.get_children():
            self.warnings_tree.delete(item)
        
        # Populate errors
        for error in errors:
            self.errors_tree.insert(
                '',
                tk.END,
                values=(
                    error.get('row', ''),
                    error.get('column', ''),
                    error.get('message', ''),
                    str(error.get('value', ''))[:50]  # Truncate long values
                )
            )
        
        # Populate warnings
        for warning in warnings:
            self.warnings_tree.insert(
                '',
                tk.END,
                values=(
                    warning.get('row', ''),
                    warning.get('column', ''),
                    warning.get('message', ''),
                    str(warning.get('value', ''))[:50]  # Truncate long values
                )
            )
    
    def generate_output_csv(self):
        """Generate output CSV file with validation results."""
        if not self.validation_results:
            messagebox.showwarning("No Data", "Please validate the file first.")
            return
        
        # Ask for output location
        output_path = filedialog.asksaveasfilename(
            title="Save Output CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        
        if not output_path:
            return
        
        # Prepare output data
        output_data = []
        
        for item in self.validation_results['data']:
            output_row = {
                'Row': item.get('row', ''),
                'Term Name': item.get('Term Name', ''),
                'Term Code': item.get('Term Code', ''),
                'Is Default Term': item.get('Is Default Term', ''),
                'Term Year': item.get('Term Year', ''),
                'Season': item.get('Season', ''),
                'Term Number': item.get('Term Number', ''),
                'Week': item.get('Week', ''),
                'Term Order': item.get('Term Order', ''),
                'Start Date': item.get('Start Date', ''),
                'End Date': item.get('End Date', ''),
                'Status': item.get('Status', '')
            }
            
            # Add error messages for this row
            row_errors = [e for e in self.validation_results['errors'] if e.get('row') == item.get('row')]
            if row_errors:
                error_messages = '; '.join([e.get('message', '') for e in row_errors])
                output_row['Errors'] = error_messages
            else:
                output_row['Errors'] = ''
            
            # Add warning messages for this row
            row_warnings = [w for w in self.validation_results['warnings'] if w.get('row') == item.get('row')]
            if row_warnings:
                warning_messages = '; '.join([w.get('message', '') for w in row_warnings])
                output_row['Warnings'] = warning_messages
            else:
                output_row['Warnings'] = ''
            
            output_data.append(output_row)
        
        # Write CSV
        error = FileHandler.write_csv(output_data, output_path)
        
        if error:
            messagebox.showerror("Error", f"Failed to save CSV: {error}")
        else:
            messagebox.showinfo("Success", f"Output CSV saved successfully!\n\n{output_path}")
    
    def show_column_mapping_dialog(self, file_columns, section_name: str):
        """
        Show a dialog to map file columns to required columns.
        
        Args:
            file_columns: List of column names from the uploaded file
            section_name: Name of the current section
            
        Returns:
            Dictionary mapping standard column names to file column names, or None if cancelled
        """
        # Get section configuration
        config = get_section_config(section_name)
        if not config:
            return None
        
        required_columns = config.required_columns
        optional_columns = config.optional_columns
        all_standard_columns = config.get_all_columns()
        
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Map Columns")
        dialog.geometry("700x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Title
        title_label = tk.Label(
            dialog,
            text="Map File Columns to Required Columns",
            font=('Arial', 14, 'bold'),
            pady=10
        )
        title_label.pack()
        
        # Instructions
        instructions = tk.Label(
            dialog,
            text="Please map each required column to a column from your file.\nRequired columns are marked with *",
            font=('Arial', 10),
            fg='#7f8c8d',
            pady=5
        )
        instructions.pack()
        
        # Create scrollable frame
        canvas = tk.Canvas(dialog, bg='white')
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mapping storage
        mapping_vars = {}
        
        # Add "None" option to file columns
        file_columns_with_none = [''] + file_columns
        
        # Create mapping rows
        for i, std_col in enumerate(all_standard_columns):
            row_frame = tk.Frame(scrollable_frame, bg='white', pady=5)
            row_frame.pack(fill=tk.X, padx=20, pady=2)
            
            # Standard column label
            is_required = std_col in required_columns
            label_text = f"{std_col}*" if is_required else std_col
            label_color = '#e74c3c' if is_required else '#2c3e50'
            
            col_label = tk.Label(
                row_frame,
                text=label_text,
                font=('Arial', 10, 'bold' if is_required else 'normal'),
                fg=label_color,
                width=20,
                anchor='w'
            )
            col_label.pack(side=tk.LEFT, padx=(0, 10))
            
            # Arrow
            arrow_label = tk.Label(row_frame, text="→", font=('Arial', 12), fg='#7f8c8d')
            arrow_label.pack(side=tk.LEFT, padx=5)
            
            # Dropdown for file columns
            var = tk.StringVar()
            
            # Try to auto-match (case-insensitive)
            auto_match = None
            for file_col in file_columns:
                if file_col.lower().strip() == std_col.lower().strip():
                    auto_match = file_col
                    break
            
            if auto_match:
                var.set(auto_match)
            else:
                var.set('')  # Default to empty
            
            dropdown = ttk.Combobox(
                row_frame,
                textvariable=var,
                values=file_columns_with_none,
                state='readonly',
                width=30
            )
            dropdown.pack(side=tk.LEFT)
            
            mapping_vars[std_col] = var
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        
        # Result storage
        result = {'mapping': None, 'cancelled': False}
        
        # Buttons
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=10)
        
        def on_ok():
            # Validate required columns are mapped
            mapping = {}
            missing_required = []
            
            for std_col in all_standard_columns:
                file_col = mapping_vars[std_col].get().strip()
                if file_col:
                    mapping[std_col] = file_col
                elif std_col in required_columns:
                    missing_required.append(std_col)
            
            if missing_required:
                messagebox.showerror(
                    "Missing Required Columns",
                    f"Please map the following required columns:\n{', '.join(missing_required)}"
                )
                return
            
            result['mapping'] = mapping
            dialog.destroy()
        
        def on_cancel():
            result['cancelled'] = True
            dialog.destroy()
        
        ok_btn = tk.Button(
            button_frame,
            text="OK",
            font=('Arial', 11),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=5,
            command=on_ok
        )
        ok_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(
            button_frame,
            text="Cancel",
            font=('Arial', 11),
            bg='#95a5a6',
            fg='white',
            padx=20,
            pady=5,
            command=on_cancel
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Wait for dialog to close
        dialog.wait_window()
        
        if result['cancelled']:
            return None
        
        return result['mapping']
    
    def apply_column_mapping(self, df, mapping):
        """
        Apply column mapping to dataframe, renaming columns to standard names.
        
        Args:
            df: Original dataframe
            mapping: Dictionary mapping standard column names to file column names
            
        Returns:
            Dataframe with standard column names
        """
        # Create a copy
        df_mapped = df.copy()
        
        # Rename columns according to mapping
        rename_dict = {file_col: std_col for std_col, file_col in mapping.items()}
        df_mapped = df_mapped.rename(columns=rename_dict)
        
        # Keep only mapped columns (plus any unmapped columns for reference)
        # Actually, we want to keep all original columns but rename the mapped ones
        return df_mapped
    
    def get_validator_for_section(self, section_name: str):
        """
        Get the appropriate validator for a section.
        
        Args:
            section_name: Name of the section
            
        Returns:
            Validator instance or None
        """
        if section_name == "Terms":
            return TermsValidator()
        # Add other validators as they are implemented
        # elif section_name == "Programs":
        #     return ProgramsValidator()
        # elif section_name == "Cohorts":
        #     return CohortsValidator()
        # elif section_name == "Courses":
        #     return CoursesValidator()
        return None


def main():
    """Main entry point."""
    root = tk.Tk()
    app = DataValidatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()


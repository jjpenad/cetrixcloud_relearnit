"""
View: Handles all UI components and presentation.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from typing import Dict, List, Optional, Callable


class MainView:
    """Main view component - handles all UI."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Data Validator Tool")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        # UI Components
        self.content_container = None
        self.sidebar = None
        self.section_buttons = {}
        
        # Section-specific UI components
        self.file_label = None
        self.validate_btn = None
        self.preview_tree = None
        self.preview_count_label = None
        self.errors_tree = None
        self.warnings_tree = None
        self.collapse_btn = None
        self.generate_btn = None
        self.generate_records_btn = None
        self.main_paned = None
        self.errors_warnings_pane = None
        self.errors_warnings_container = None
        self.results_notebook = None
        self.errors_warnings_expanded = False
        self.errors_warnings_pane_id = None
        
        # Business rules sidebar
        self.rules_sidebar = None
        self.rules_container = None
        self.rules_canvas = None
        
        # Callbacks (set by controller)
        self.on_section_switch = None
        self.on_file_upload = None
        self.on_validate = None
        self.on_generate_csv = None
        self.on_generate_records = None
        self.on_toggle_errors_warnings = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface."""
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.setup_sidebar(main_container)
        # Setup right sidebar first to reserve its space
        self.setup_rules_sidebar(main_container)
        # Then setup content area (will take remaining space)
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
        
        # Academic Setup subtitle
        academic_subtitle = tk.Label(
            sidebar,
            text="Academic Setup",
            font=('Arial', 12, 'bold'),
            bg='#2c3e50',
            fg='#3498db',
            pady=10,
            padx=20,
            anchor='w'
        )
        academic_subtitle.pack(fill=tk.X, pady=(0, 5))
        
        # Academic Setup sections
        academic_sections = ["Terms", "Programs", "Cohorts", "Courses"]
        
        for section in academic_sections:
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
                command=lambda s=section: self._on_section_click(s)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.section_buttons[section] = {
                'button': btn,
                'status': status_indicator
            }
        
        # Separator before next section
        separator2 = tk.Frame(sidebar, bg='#34495e', height=2)
        separator2.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        # Students and Courses subtitle
        students_subtitle = tk.Label(
            sidebar,
            text="Students and Courses",
            font=('Arial', 12, 'bold'),
            bg='#2c3e50',
            fg='#3498db',
            pady=10,
            padx=20,
            anchor='w'
        )
        students_subtitle.pack(fill=tk.X, pady=(0, 5))
        
        # Students and Courses sections
        student_sections = ["Student Data", "Course Registration Data"]
        
        for section in student_sections:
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
                command=lambda s=section: self._on_section_click(s)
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
    
    def _on_section_click(self, section: str):
        """Handle section button click."""
        if self.on_section_switch:
            self.on_section_switch(section)
    
    def setup_content_area(self, parent):
        """Setup the main content area."""
        content_frame = tk.Frame(parent, bg='white')
        # Pack on left, fill both directions, expand to take remaining space
        # Right sidebar is already packed first, so this takes the middle space
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.content_container = tk.Frame(content_frame, bg='white')
        self.content_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
    
    def setup_rules_sidebar(self, parent):
        """Setup the right sidebar with business rules."""
        self.rules_sidebar = tk.Frame(parent, bg='#34495e', width=300)
        self.rules_sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=0, pady=0)
        self.rules_sidebar.pack_propagate(False)
        
        # Title
        rules_title = tk.Label(
            self.rules_sidebar,
            text="Business Rules",
            font=('Arial', 16, 'bold'),
            bg='#34495e',
            fg='white',
            pady=20
        )
        rules_title.pack()
        
        # Separator
        separator = tk.Frame(self.rules_sidebar, bg='#2c3e50', height=2)
        separator.pack(fill=tk.X, padx=20, pady=10)
        
        # Rules container (scrollable)
        rules_canvas = tk.Canvas(self.rules_sidebar, bg='#34495e', highlightthickness=0)
        rules_scrollbar = tk.Scrollbar(self.rules_sidebar, orient="vertical", command=rules_canvas.yview)
        rules_scrollable = tk.Frame(rules_canvas, bg='#34495e')
        
        def update_scrollregion(event=None):
            rules_canvas.configure(scrollregion=rules_canvas.bbox("all"))
        
        rules_scrollable.bind("<Configure>", update_scrollregion)
        
        canvas_window = rules_canvas.create_window((0, 0), window=rules_scrollable, anchor="nw")
        rules_canvas.configure(yscrollcommand=rules_scrollbar.set)
        
        # Bind mouse wheel to canvas
        def on_mousewheel(event):
            rules_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        rules_canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Update canvas window width when canvas is resized
        def configure_canvas_width(event):
            canvas_width = event.width
            rules_canvas.itemconfig(canvas_window, width=canvas_width)
        
        rules_canvas.bind("<Configure>", configure_canvas_width)
        
        self.rules_container = rules_scrollable
        self.rules_canvas = rules_canvas  # Store reference for scroll updates
        
        rules_canvas.pack(side="left", fill="both", expand=True)
        rules_scrollbar.pack(side="right", fill="y")
    
    def display_business_rules(self, section_name: str):
        """Display business rules for a section."""
        if not self.rules_container:
            return
        
        # Clear existing rules
        for widget in self.rules_container.winfo_children():
            widget.destroy()
        
        # Get rules for section
        rules = self._get_rules_for_section(section_name)
        
        if not rules:
            no_rules = tk.Label(
                self.rules_container,
                text="No rules defined",
                font=('Arial', 10),
                bg='#34495e',
                fg='#95a5a6',
                pady=20
            )
            no_rules.pack()
            return
        
        # Display rules
        for rule in rules:
            rule_frame = tk.Frame(self.rules_container, bg='#34495e', pady=10)
            rule_frame.pack(fill=tk.X, padx=15, pady=5)
            
            # Rule title
            rule_title = tk.Label(
                rule_frame,
                text=rule['title'],
                font=('Arial', 11, 'bold'),
                bg='#34495e',
                fg='#3498db',
                anchor='w'
            )
            rule_title.pack(fill=tk.X, pady=(0, 5))
            
            # Rule description
            rule_desc = tk.Label(
                rule_frame,
                text=rule['description'],
                font=('Arial', 9),
                bg='#34495e',
                fg='#ecf0f1',
                anchor='w',
                justify='left',
                wraplength=250
            )
            rule_desc.pack(fill=tk.X)
        
        # Update scroll region after adding all rules
        if self.rules_canvas:
            self.rules_canvas.update_idletasks()
            self.rules_canvas.configure(scrollregion=self.rules_canvas.bbox("all"))
    
    def _get_rules_for_section(self, section_name: str) -> List[Dict]:
        """Get business rules for a section."""
        rules = {
            "Terms": [
                {
                    'title': 'Required Fields',
                    'description': 'Term Name, Term Number, and Week are mandatory fields.'
                },
                {
                    'title': 'Term Number',
                    'description': 'Must be either "Term 1" or "Term 2".'
                },
                {
                    'title': 'Week',
                    'description': 'Must be a positive integer.'
                },
                {
                    'title': 'Season',
                    'description': 'If provided, must be one of: Spring, Winter, Fall, Summer.'
                },
                {
                    'title': 'Date Format',
                    'description': 'Dates must be in dd/mm/yyyy format.'
                },
                {
                    'title': 'Date Range',
                    'description': 'End Date must be after Start Date.'
                },
                {
                    'title': 'No Overlaps',
                    'description': 'Terms in the same year cannot have overlapping date ranges.'
                },
                {
                    'title': 'Term Code',
                    'description': 'Optional. If not provided, it will need to be generated.'
                }
            ],
            "Programs": [
                {
                    'title': 'Required Fields',
                    'description': 'M365 Dynamics Id, Name, Degree Type, and University are mandatory.'
                },
                {
                    'title': 'Code Field',
                    'description': 'Optional. If not provided, the Name will be used as the Code.'
                },
                {
                    'title': 'Unique Codes',
                    'description': 'Code values must be unique across all programs. Duplicate codes are not allowed.'
                },
                {
                    'title': 'Unique M365 Dynamics Id',
                    'description': 'M365 Dynamics Id must be unique across all programs. Duplicate IDs are not allowed.'
                },
                {
                    'title': 'Degree Type',
                    'description': 'Must be one of: Bachelors, Doctoral, Masters.'
                },
                {
                    'title': 'University',
                    'description': 'Must be one of: Concordia St. Paul, Concordia University of Chicago, Valparaiso University.'
                }
            ],
            "Cohorts": [
                {
                    'title': 'Required Fields',
                    'description': 'M365 Dynamics Id, Cohort Name, Program, Starting Term, Ending Term, Rate perCredit, and Revenue Percentage are mandatory.'
                },
                {
                    'title': 'Cohort Id',
                    'description': 'Optional. If provided, must be unique across all cohorts.'
                },
                {
                    'title': 'Unique M365 Dynamics Id',
                    'description': 'M365 Dynamics Id must be unique across all cohorts. Duplicate IDs are not allowed.'
                },
                {
                    'title': 'Program Reference',
                    'description': 'Program must reference an existing Program Code from the Programs section.'
                },
                {
                    'title': 'Term References',
                    'description': 'Starting Term and Ending Term must reference existing Terms. Format: "Season Year Term Number" (e.g., "Summer 2026 Term 1").'
                },
                {
                    'title': 'Numeric Fields',
                    'description': 'Rate perCredit and Revenue Percentage must be valid numbers.'
                }
            ],
            "Courses": [
                {
                    'title': 'Required Fields',
                    'description': 'M365 Dynamics Id, Course Name, Course Number, Number of Credits, and Program are mandatory.'
                },
                {
                    'title': 'Optional Fields',
                    'description': 'Revenue Percentage and Rate per Credit are optional. If provided, they must be valid numbers.'
                },
                {
                    'title': 'Unique M365 Dynamics Id',
                    'description': 'M365 Dynamics Id must be unique across all courses. Duplicate IDs are not allowed.'
                },
                {
                    'title': 'Unique Course Number',
                    'description': 'Course Number must be unique across all courses. Duplicate course numbers are not allowed. Hyphens and whitespace are automatically removed for consistency.'
                },
                {
                    'title': 'Program Reference',
                    'description': 'Program must reference an existing Program Code from the Programs section.'
                },
                {
                    'title': 'Numeric Fields',
                    'description': 'Number of Credits must be a positive number. Revenue Percentage and Rate per Credit (if provided) must be valid numbers. Rate per Credit must be positive if provided.'
                }
            ],
            "Student Data": [
                {
                    'title': 'Required Fields',
                    'description': 'Start Term, G28, Student Id, First Name, and Last Name are mandatory. Email is optional.'
                },
                {
                    'title': 'Start Term Format',
                    'description': 'Start Term must be in format YYYYTT where TT is: 10 (Summer), 20 (Fall), or 30 (Spring). Example: 202610 for Summer 2026.'
                },
                {
                    'title': 'G28 Field',
                    'description': 'G28 determines Term number: W/w = Term 1, Z = Term 2. If empty, defaults to Term 1.'
                },
                {
                    'title': 'Student Term Column',
                    'description': 'A "Student Term" column is automatically generated from Start Term and G28. Format: "Season Year Term Number" (e.g., "Summer 2025 Term 1"). This term must exist in the Terms section.'
                },
                {
                    'title': 'Unique Student Id',
                    'description': 'Student Id must be unique and non-empty. Duplicate Student IDs are automatically removed (first occurrence kept) when the file is uploaded.'
                },
                {
                    'title': 'Email Validation',
                    'description': 'Email is optional. If provided, it must be a valid email address format.'
                },
                {
                    'title': 'Duplicate Handling',
                    'description': 'Duplicate Student IDs are automatically removed when the file is uploaded, keeping the first occurrence. If duplicates have different emails, an error will be shown during validation.'
                }
            ],
            "Course Registration Data": [
                {
                    'title': 'Required Fields',
                    'description': 'Student Id, Term, G28, SUBJ_CODE, COURSE_NUMBER, and RSTS_DESC are mandatory fields.'
                },
                {
                    'title': 'Term Format',
                    'description': 'Term must be in format YYYYTT where TT is: 10 (Summer), 20 (Fall), or 30 (Spring). Example: 202610 for Summer 2026.'
                },
                {
                    'title': 'G28 Field',
                    'description': 'G28 determines Term number: W/w = Term 1, Z = Term 2. If empty, defaults to Term 1.'
                },
                {
                    'title': 'Course Enrollment Term Column',
                    'description': 'A "Course Enrollment Term" column is automatically generated from Term and G28. Format: "Season Year Term Number" (e.g., "Summer 2025 Term 1"). This term must exist in the Terms section.'
                },
                {
                    'title': 'Course Enrollment Key Column',
                    'description': 'A "Course Enrollment Key" column is automatically generated as {Student Id}-{Course Code}-{Course Enrollment Term}. This is a unique identifier for each course enrollment record.'
                },
                {
                    'title': 'Student Id Validation',
                    'description': 'Student Id must exist in the Student Data section. Format is like H00102841.'
                },
                {
                    'title': 'SUBJ_CODE',
                    'description': 'SUBJ_CODE is a required text field for course enrollment.'
                },
                {
                    'title': 'COURSE_NUMBER',
                    'description': 'COURSE_NUMBER is a required numeric field for course enrollment.'
                },
                {
                    'title': 'Course Code Generation',
                    'description': 'Course Code is automatically generated as SUBJ_CODE + COURSE_NUMBER (e.g., "MATH101"). Hyphens and whitespace are automatically removed from SUBJ_CODE and COURSE_NUMBER before combining.'
                },
                {
                    'title': 'RSTS_DESC (Required)',
                    'description': 'RSTS_DESC is a required field. Allowed values: **Web Registered**, **Registered**, Student Drop - 100% Refund, Drop/Delete 100% Refund, Withdrawal - 0% Refund, Drop per Administration, Administrative Drop, Drop - 50% Refund.'
                },
                {
                    'title': 'Grade (Optional)',
                    'description': 'Grade is optional. If provided, must be one of: A, P, N, F, A-, C+, B, C, W, I, D+, B+, D, A+, B-, D-, F-, F+.'
                },
                {
                    'title': 'Optional Fields',
                    'description': 'Advisor, PTRM_Code, and Grade are optional fields.'
                },
                {
                    'title': 'Output File',
                    'description': 'Generating CSV will create a single file containing all columns including Student Id, Term, G28, SUBJ_CODE, COURSE_NUMBER, RSTS_DESC, Grade, Advisor, PTRM_Code, Course Code, Course Enrollment Term, Course Enrollment Key, and Enrollment Display.'
                }
            ]
        }
        
        return rules.get(section_name, [])
    
    def clear_content(self):
        """Clear the content area."""
        for widget in self.content_container.winfo_children():
            widget.destroy()
        # Reset section-specific components
        self.errors_warnings_expanded = False
        self.errors_warnings_pane_id = None
        # Reset preview tree reference (widget will be destroyed)
        self.preview_tree = None
        self.main_paned = None
        self.errors_warnings_pane = None
        self.errors_warnings_container = None
        self.results_notebook = None
        self.errors_tree = None
        self.warnings_tree = None
        self.preview_count_label = None
        self.collapse_btn = None
    
    def show_section_header(self, display_name: str, description: str):
        """Display section header (title and description)."""
        title = tk.Label(
            self.content_container,
            text=display_name,
            font=('Arial', 24, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        title.pack(pady=(0, 10))
        
        desc = tk.Label(
            self.content_container,
            text=description,
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d',
            wraplength=800
        )
        desc.pack(pady=(0, 30))
    
    def show_file_upload_ui(self):
        """Show file upload UI components."""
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
            command=self._on_upload_click
        )
        upload_btn.pack(side=tk.LEFT)
        
        self.validate_btn = tk.Button(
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
            command=self._on_validate_click,
            state=tk.DISABLED
        )
        self.validate_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        self.generate_records_btn = tk.Button(
            upload_frame,
            text="Generate",
            font=('Arial', 11),
            bg='#9b59b6',
            fg='white',
            activebackground='#8e44ad',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self._on_generate_records_click
        )
        self.generate_records_btn.pack(side=tk.LEFT, padx=(10, 0))
    
    def _on_upload_click(self):
        """Handle upload button click."""
        if self.on_file_upload:
            self.on_file_upload()
    
    def _on_validate_click(self):
        """Handle validate button click."""
        if self.on_validate:
            self.on_validate()
    
    def _on_generate_records_click(self):
        """Handle generate records button click."""
        if self.on_generate_records:
            self.on_generate_records()
    
    def ask_open_file(self, title: str, filetypes: List[tuple]) -> Optional[str]:
        """Show file open dialog."""
        return filedialog.askopenfilename(title=title, filetypes=filetypes)
    
    def ask_save_file(self, title: str, defaultextension: str, filetypes: List[tuple]) -> Optional[str]:
        """Show file save dialog."""
        return filedialog.asksaveasfilename(
            title=title,
            defaultextension=defaultextension,
            filetypes=filetypes
        )
    
    def ask_directory(self, title: str) -> Optional[str]:
        """Show directory selection dialog."""
        return filedialog.askdirectory(title=title)
    
    def show_error(self, title: str, message: str):
        """Show error message."""
        messagebox.showerror(title, message)
    
    def show_warning(self, title: str, message: str):
        """Show warning message."""
        messagebox.showwarning(title, message)
    
    def show_info(self, title: str, message: str):
        """Show info message."""
        messagebox.showinfo(title, message)
    
    def update_file_label(self, text: str, color: str = '#7f8c8d'):
        """Update file label."""
        if self.file_label:
            self.file_label.config(text=text, fg=color)
    
    def set_validate_button_enabled(self, enabled: bool):
        """Enable/disable validate button."""
        if self.validate_btn:
            self.validate_btn.config(state=tk.NORMAL if enabled else tk.DISABLED)
    
    def set_generate_button_enabled(self, enabled: bool):
        """Enable/disable generate button."""
        if self.generate_btn:
            self.generate_btn.config(state=tk.NORMAL if enabled else tk.DISABLED)
    
    def update_section_buttons(self, current_section: str, section_status: Dict[str, bool]):
        """Update section button appearance."""
        for section, widgets in self.section_buttons.items():
            if section == current_section:
                widgets['button'].config(bg='#3498db', fg='white')
            elif section_status.get(section, False):
                widgets['button'].config(bg='#27ae60', fg='white')
                widgets['status'].config(text="✓", fg='#27ae60')
            else:
                widgets['button'].config(bg='#34495e', fg='white')
                widgets['status'].config(text="○", fg='#95a5a6')
    
    # Preview methods
    def setup_preview_area(self):
        """Setup preview area with paned window."""
        self.main_paned = ttk.PanedWindow(self.content_container, orient=tk.VERTICAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        # Top pane: Preview section
        preview_pane = tk.Frame(self.main_paned, bg='white')
        self.main_paned.add(preview_pane, weight=3)
        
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
        
        self.preview_count_label = tk.Label(
            preview_label_frame,
            text="",
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d'
        )
        self.preview_count_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Preview table
        preview_table_frame = tk.Frame(preview_pane, bg='white', relief=tk.SUNKEN, bd=1)
        preview_table_frame.pack(fill=tk.BOTH, expand=True)
        
        preview_v_scroll = tk.Scrollbar(preview_table_frame, orient=tk.VERTICAL)
        preview_h_scroll = tk.Scrollbar(preview_table_frame, orient=tk.HORIZONTAL)
        preview_v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        preview_h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.preview_tree = ttk.Treeview(
            preview_table_frame,
            yscrollcommand=preview_v_scroll.set,
            xscrollcommand=preview_h_scroll.set,
            takefocus=0
        )
        preview_v_scroll.config(command=self.preview_tree.yview)
        preview_h_scroll.config(command=self.preview_tree.xview)
        self.preview_tree.pack(fill=tk.BOTH, expand=True)
        
        # Bottom pane: Errors/Warnings section
        self.errors_warnings_pane = tk.Frame(self.main_paned, bg='white')
        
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
            command=self._on_toggle_errors_warnings
        )
        self.collapse_btn.pack(fill=tk.X)
        
        # Errors/Warnings container
        self.errors_warnings_container = tk.Frame(self.errors_warnings_pane, bg='white')
        self.errors_warnings_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Notebook for tabs
        self.results_notebook = ttk.Notebook(self.errors_warnings_container)
        self.results_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Errors tab
        errors_frame = tk.Frame(self.results_notebook, bg='white')
        self.results_notebook.add(errors_frame, text="Errors")
        
        errors_scroll = tk.Scrollbar(errors_frame)
        errors_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.errors_tree = ttk.Treeview(
            errors_frame,
            columns=('Row', 'Column', 'Message', 'Value'),
            show='headings',
            yscrollcommand=errors_scroll.set,
            takefocus=0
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
            takefocus=0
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
            command=self._on_generate_click,
            state=tk.DISABLED
        )
        self.generate_btn.pack(side=tk.RIGHT)
    
    def _on_toggle_errors_warnings(self):
        """Handle toggle errors/warnings button click."""
        if self.on_toggle_errors_warnings:
            self.on_toggle_errors_warnings()
    
    def _on_generate_click(self):
        """Handle generate CSV button click."""
        if self.on_generate_csv:
            self.on_generate_csv()
    
    def display_preview(self, df: pd.DataFrame):
        """Display data preview."""
        # Ensure preview area exists
        if self.preview_tree is None:
            if self.content_container:
                self.setup_preview_area()
            else:
                return
        
        # Check if widget still exists (might have been destroyed)
        widget_exists = False
        try:
            # Try to access the widget to see if it still exists
            widget_exists = self.preview_tree.winfo_exists()
        except tk.TclError:
            widget_exists = False
        
        if not widget_exists:
            # Widget was destroyed, recreate preview area
            if self.content_container:
                self.setup_preview_area()
                # Continue to display data after recreation
            else:
                return
        
        # Clear existing items
        try:
            for item in self.preview_tree.get_children():
                self.preview_tree.delete(item)
        except tk.TclError:
            # Widget was destroyed during operation, recreate and retry
            if self.content_container:
                self.setup_preview_area()
                # Retry after recreation
                try:
                    for item in self.preview_tree.get_children():
                        self.preview_tree.delete(item)
                except tk.TclError:
                    return
            else:
                return
        
        # Clear columns
        try:
            columns = list(self.preview_tree['columns'])
            for col in columns:
                self.preview_tree.heading(col, text='')
                self.preview_tree.column(col, width=0)
        except tk.TclError:
            return
        
        if df is None or df.empty:
            if self.preview_count_label:
                try:
                    self.preview_count_label.config(text="(No data)")
                except tk.TclError:
                    pass
            return
        
        # Set columns
        try:
            columns = list(df.columns)
            self.preview_tree['columns'] = columns
            self.preview_tree['show'] = 'headings'
            
            for col in columns:
                self.preview_tree.heading(col, text=col)
                self.preview_tree.column(col, width=120, minwidth=80)
            
            # Insert data
            max_preview_rows = 100
            preview_df = df.head(max_preview_rows)
            
            for idx, row in preview_df.iterrows():
                values = [str(val) if pd.notna(val) else '' for val in row]
                self.preview_tree.insert('', tk.END, values=values)
            
            # Update count
            total_rows = len(df)
            if self.preview_count_label:
                try:
                    if total_rows > max_preview_rows:
                        self.preview_count_label.config(
                            text=f"({total_rows} rows total, showing first {max_preview_rows})"
                        )
                    else:
                        self.preview_count_label.config(text=f"({total_rows} rows)")
                except tk.TclError:
                    pass
        except tk.TclError:
            # Widget destroyed during operation
            return
    
    def display_validation_results(self, errors: List[Dict], warnings: List[Dict]):
        """Display validation results."""
        # Clear existing items
        if self.errors_tree:
            for item in self.errors_tree.get_children():
                self.errors_tree.delete(item)
        
        if self.warnings_tree:
            for item in self.warnings_tree.get_children():
                self.warnings_tree.delete(item)
        
        # Populate errors with color coding for relationship errors
        if self.errors_tree:
            # Configure tags for relationship errors
            self.errors_tree.tag_configure('relationship_error', background='#ffe6e6')  # Light red background
            
            for error in errors:
                is_relationship = error.get('is_relationship_error', False)
                item_id = self.errors_tree.insert(
                    '',
                    tk.END,
                    values=(
                        error.get('row', ''),
                        error.get('column', ''),
                        error.get('message', ''),
                        str(error.get('value', ''))[:50]
                    ),
                    tags=('relationship_error',) if is_relationship else ()
                )
        
        # Populate warnings
        if self.warnings_tree:
            for warning in warnings:
                self.warnings_tree.insert(
                    '',
                    tk.END,
                    values=(
                        warning.get('row', ''),
                        warning.get('column', ''),
                        warning.get('message', ''),
                        str(warning.get('value', ''))[:50]
                    )
                )
    
    def toggle_errors_warnings_section(self, expanded: bool, error_count: int = 0, warning_count: int = 0):
        """Toggle errors/warnings section visibility."""
        if expanded:
            if self.main_paned:
                # Check if pane is already added to avoid duplicate add error
                pane_str = str(self.errors_warnings_pane)
                try:
                    panes = self.main_paned.panes()
                    if pane_str in panes:
                        # Pane already exists, find its index
                        for i, pane in enumerate(panes):
                            if pane == pane_str:
                                self.errors_warnings_pane_id = i
                                break
                    else:
                        # Pane not in paned window, add it
                        if self.errors_warnings_pane_id is None:
                            self.errors_warnings_pane_id = self.main_paned.add(
                                self.errors_warnings_pane,
                                weight=1
                            )
                except (tk.TclError, AttributeError):
                    # If there's an error checking, try to add it anyway
                    try:
                        if self.errors_warnings_pane_id is None:
                            self.errors_warnings_pane_id = self.main_paned.add(
                                self.errors_warnings_pane,
                                weight=1
                            )
                    except tk.TclError:
                        # Pane might already be added, just continue
                        pass
            
            # Update button text with current counts
            if error_count > 0 or warning_count > 0:
                text = f"▼ Errors & Warnings ({error_count} errors, {warning_count} warnings)"
            else:
                text = "▼ Errors & Warnings (No issues found)"
            self.collapse_btn.config(text=text)
        else:
            if self.errors_warnings_pane_id is not None and self.main_paned:
                self.main_paned.forget(self.errors_warnings_pane_id)
                self.errors_warnings_pane_id = None
            
            # Update button text - preserve count when collapsing
            if error_count > 0 or warning_count > 0:
                text = f"▶ Errors & Warnings ({error_count} errors, {warning_count} warnings)"
            else:
                text = "▶ Errors & Warnings"
            self.collapse_btn.config(text=text)
        
        self.errors_warnings_expanded = expanded


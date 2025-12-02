"""
Programs code generation dialog.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional


class ProgramsGeneratorDialog:
    """Dialog for generating Program codes."""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = {'cancelled': True, 'generate_codes': False}
        
        self.dialog = None
        self.generate_codes_var = None
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Generate Program Codes")
        self.dialog.geometry("400x200")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Configure dialog background
        self.dialog.config(bg='#f0f0f0')
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Title frame
        title_frame = tk.Frame(self.dialog, bg='#2c3e50', pady=15)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame,
            text="Generate Program Codes",
            font=('Arial', 16, 'bold'),
            bg='#2c3e50',
            fg='white',
            pady=10
        )
        title_label.pack()
        
        # Main content
        main_frame = tk.Frame(self.dialog, bg='#f0f0f0', padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Question
        question_label = tk.Label(
            main_frame,
            text="Would you like to generate codes for programs\nthat don't have a code?",
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#2c3e50',
            justify='center'
        )
        question_label.pack(pady=20)
        
        # Radio buttons
        options_frame = tk.Frame(main_frame, bg='#f0f0f0')
        options_frame.pack(pady=10)
        
        self.generate_codes_var = tk.StringVar(value="Yes")
        
        yes_radio = tk.Radiobutton(
            options_frame,
            text="Yes",
            variable=self.generate_codes_var,
            value="Yes",
            font=('Arial', 11),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white'
        )
        yes_radio.pack(side=tk.LEFT, padx=20)
        
        no_radio = tk.Radiobutton(
            options_frame,
            text="No",
            variable=self.generate_codes_var,
            value="No",
            font=('Arial', 11),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white'
        )
        no_radio.pack(side=tk.LEFT, padx=20)
        
        # Buttons
        button_frame = tk.Frame(self.dialog, pady=15, bg='#f0f0f0')
        button_frame.pack(fill=tk.X)
        
        generate_btn = tk.Button(
            button_frame,
            text="Continue",
            font=('Arial', 11),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=5,
            command=self._on_continue
        )
        generate_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(
            button_frame,
            text="Cancel",
            font=('Arial', 11),
            bg='#95a5a6',
            fg='white',
            padx=20,
            pady=5,
            command=self._on_cancel
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def _on_continue(self):
        """Handle Continue button click."""
        self.result = {
            'cancelled': False,
            'generate_codes': self.generate_codes_var.get() == "Yes"
        }
        self.dialog.destroy()
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        self.result['cancelled'] = True
        self.dialog.destroy()
    
    def show(self) -> Optional[bool]:
        """Show dialog and return True if generate codes, False if not, None if cancelled."""
        self.dialog.wait_window()
        
        if self.result['cancelled']:
            return None
        
        return self.result['generate_codes']


"""
Column mapping dialog view.
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional


class AutocompleteCombobox(ttk.Combobox):
    """A Combobox that supports typing and filtering when dropdown is open."""
    
    def __init__(self, parent, values, **kwargs):
        super().__init__(parent, **kwargs)
        self._all_values = list(values) if values else []
        self._filtered_values = self._all_values.copy()
        
        # Set initial values
        self['values'] = self._all_values
        self['state'] = 'normal'
        
        # Store textvariable if provided
        self._textvar = kwargs.get('textvariable', None)
        if self._textvar:
            # Trace changes to textvariable
            self._textvar.trace_add('write', self._on_textvar_change)
        
        # Bind to entry widget for typing support
        self.after_idle(self._setup_typing_support)
        self.after(50, self._setup_typing_support)  # Try again after a delay
    
    def _setup_typing_support(self):
        """Setup typing support that works even when dropdown is open."""
        def on_key_press(event):
            """Handle key press - don't prevent default behavior."""
            # Allow all keys to be processed normally
            if event.char and event.char.isprintable():
                # Schedule filtering after character is inserted
                self.after(1, self._filter_values)
            return None
        
        def on_key_release(event):
            """Handle key release."""
            # Skip navigation keys that should work normally
            if event.keysym in ['Up', 'Down', 'Return', 'Tab', 'Escape', 
                               'Shift_L', 'Shift_R', 'Control_L', 'Control_R',
                               'Alt_L', 'Alt_R']:
                return
            
            # Filter for printable characters
            if event.char and event.char.isprintable():
                self._filter_values()
        
        # Bind to entry widget directly
        try:
            entry = self.children.get('!entry')
            if entry:
                entry.bind('<KeyPress>', on_key_press, add='+')
                entry.bind('<KeyRelease>', on_key_release, add='+')
        except:
            pass
        
        # Also bind to combobox itself
        self.bind('<KeyPress>', on_key_press, add='+')
        self.bind('<KeyRelease>', on_key_release, add='+')
    
    def _on_textvar_change(self, *args):
        """Handle textvariable changes."""
        self.after_idle(self._filter_values)
    
    def _filter_values(self):
        """Filter values based on current input."""
        # Get current value
        if self._textvar:
            current_value = self._textvar.get().strip()
        else:
            current_value = self.get().strip()
        
        # Filter values
        if current_value == '':
            self._filtered_values = self._all_values.copy()
        else:
            self._filtered_values = [v for v in self._all_values 
                                    if current_value.lower() in v.lower()]
        
        # Update combobox values - this will refresh dropdown if open
        self['values'] = self._filtered_values


class ColumnMappingDialog:
    """Dialog for mapping file columns to standard columns."""
    
    def __init__(self, parent, file_columns: List[str], required_columns: List[str], 
                 optional_columns: List[str]):
        self.parent = parent
        self.file_columns = file_columns
        self.required_columns = required_columns
        self.optional_columns = optional_columns
        self.all_standard_columns = required_columns + optional_columns
        
        self.result = {'mapping': None, 'cancelled': False}
        self.mapping_vars = {}
        
        self.dialog = None
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Map Columns")
        self.dialog.geometry("700x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Title
        title_label = tk.Label(
            self.dialog,
            text="Map File Columns to Required Columns",
            font=('Arial', 14, 'bold'),
            pady=10
        )
        title_label.pack()
        
        # Instructions
        instructions = tk.Label(
            self.dialog,
            text="Please map each required column to a column from your file.\nRequired columns are marked with *",
            font=('Arial', 10),
            fg='#7f8c8d',
            pady=5
        )
        instructions.pack()
        
        # Create scrollable frame
        canvas = tk.Canvas(self.dialog, bg='white')
        scrollbar = tk.Scrollbar(self.dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add "None" option to file columns
        file_columns_with_none = [''] + self.file_columns
        
        # Create mapping rows
        for std_col in self.all_standard_columns:
            row_frame = tk.Frame(scrollable_frame, bg='white', pady=5)
            row_frame.pack(fill=tk.X, padx=20, pady=2)
            
            # Standard column label
            is_required = std_col in self.required_columns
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
            for file_col in self.file_columns:
                if file_col.lower().strip() == std_col.lower().strip():
                    auto_match = file_col
                    break
            
            if auto_match:
                var.set(auto_match)
            else:
                var.set('')
            
            # Use custom AutocompleteCombobox for better typing support
            dropdown = AutocompleteCombobox(
                row_frame,
                values=file_columns_with_none,
                textvariable=var,
                width=30
            )
            
            dropdown.pack(side=tk.LEFT)
            
            self.mapping_vars[std_col] = var
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        
        # Buttons
        button_frame = tk.Frame(self.dialog, bg='white')
        button_frame.pack(pady=10)
        
        ok_btn = tk.Button(
            button_frame,
            text="OK",
            font=('Arial', 11),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=5,
            command=self._on_ok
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
            command=self._on_cancel
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def _on_ok(self):
        """Handle OK button click."""
        from tkinter import messagebox
        
        # Validate required columns are mapped
        mapping = {}
        missing_required = []
        
        for std_col in self.all_standard_columns:
            file_col = self.mapping_vars[std_col].get().strip()
            if file_col:
                mapping[std_col] = file_col
            elif std_col in self.required_columns:
                missing_required.append(std_col)
        
        if missing_required:
            messagebox.showerror(
                "Missing Required Columns",
                f"Please map the following required columns:\n{', '.join(missing_required)}"
            )
            return
        
        self.result['mapping'] = mapping
        self.dialog.destroy()
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        self.result['cancelled'] = True
        self.dialog.destroy()
    
    def show(self) -> Optional[Dict[str, str]]:
        """Show dialog and return mapping or None if cancelled."""
        self.dialog.wait_window()
        
        if self.result['cancelled']:
            return None
        
        return self.result['mapping']


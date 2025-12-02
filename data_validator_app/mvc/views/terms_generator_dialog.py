"""
Terms generation dialog.
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional
from datetime import datetime

try:
    from tkcalendar import DateEntry
    HAS_TKCALENDAR = True
except ImportError:
    HAS_TKCALENDAR = False


class TermsGeneratorDialog:
    """Dialog for generating Terms records."""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = {'cancelled': True, 'data': None}
        
        self.dialog = None
        self.generation_type_var = None
        self.week_start_var = None
        self.terms_per_season_var = None
        self.start_date_entry = None
        self.end_date_entry = None
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Generate Terms")
        self.dialog.geometry("520x500")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Configure dialog background to match main app
        self.dialog.config(bg='#f0f0f0')
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Title frame with styled background
        title_frame = tk.Frame(self.dialog, bg='#2c3e50', pady=15)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame,
            text="Generate Terms Records",
            font=('Arial', 16, 'bold'),
            bg='#2c3e50',
            fg='white',
            pady=10
        )
        title_label.pack()
        
        # Create scrollable frame
        canvas = tk.Canvas(self.dialog, bg='#f0f0f0', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        def update_scrollregion(event=None):
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", update_scrollregion)
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        def _bind_to_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_from_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")
        
        canvas.bind('<Enter>', _bind_to_mousewheel)
        canvas.bind('<Leave>', _unbind_from_mousewheel)
        
        # Main container (inside scrollable frame)
        main_frame = tk.Frame(scrollable_frame, padx=20, pady=10, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True, padx=0, pady=0)
        scrollbar.pack(side="right", fill="y", pady=0)
        
        # 1. Generation Type
        type_frame = tk.Frame(main_frame, bg='#f0f0f0')
        type_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            type_frame,
            text="1. Generation Type:",
            font=('Arial', 11, 'bold'),
            anchor='w',
            bg='#f0f0f0',
            fg='#2c3e50'
        ).pack(fill=tk.X, pady=(0, 5))
        
        self.generation_type_var = tk.StringVar(value="Weekly")
        
        weekly_radio = tk.Radiobutton(
            type_frame,
            text="Weekly",
            variable=self.generation_type_var,
            value="Weekly",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white',
            command=self._on_type_change
        )
        weekly_radio.pack(anchor='w', padx=20)
        
        season_radio = tk.Radiobutton(
            type_frame,
            text="By Season and Term",
            variable=self.generation_type_var,
            value="Season",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white',
            command=self._on_type_change
        )
        season_radio.pack(anchor='w', padx=20)
        
        # 2. Week Start (only for Weekly)
        self.week_start_frame = tk.Frame(main_frame, bg='#f0f0f0')
        self.week_start_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            self.week_start_frame,
            text="2. Week Starts On:",
            font=('Arial', 11, 'bold'),
            anchor='w',
            bg='#f0f0f0',
            fg='#2c3e50'
        ).pack(fill=tk.X, pady=(0, 5))
        
        self.week_start_var = tk.StringVar(value="Monday")
        
        monday_radio = tk.Radiobutton(
            self.week_start_frame,
            text="Monday",
            variable=self.week_start_var,
            value="Monday",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white'
        )
        monday_radio.pack(anchor='w', padx=20)
        
        sunday_radio = tk.Radiobutton(
            self.week_start_frame,
            text="Sunday",
            variable=self.week_start_var,
            value="Sunday",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#2c3e50',
            activebackground='#f0f0f0',
            activeforeground='#3498db',
            selectcolor='white'
        )
        sunday_radio.pack(anchor='w', padx=20)
        
        # 3. Terms per Season
        terms_frame = tk.Frame(main_frame, bg='#f0f0f0')
        terms_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            terms_frame,
            text="3. Terms per Season:",
            font=('Arial', 11, 'bold'),
            anchor='w',
            bg='#f0f0f0',
            fg='#2c3e50'
        ).pack(fill=tk.X, pady=(0, 5))
        
        self.terms_per_season_var = tk.StringVar(value="2")
        
        terms_spinbox = tk.Spinbox(
            terms_frame,
            from_=1,
            to=4,
            textvariable=self.terms_per_season_var,
            font=('Arial', 10),
            width=10
        )
        terms_spinbox.pack(anchor='w', padx=20)
        
        tk.Label(
            terms_frame,
            text="(Default: 2 - Term 1 and Term 2)",
            font=('Arial', 9),
            fg='#7f8c8d',
            anchor='w',
            bg='#f0f0f0'
        ).pack(anchor='w', padx=20, pady=(2, 0))
        
        # 4. Date Range
        date_frame = tk.Frame(main_frame, bg='#f0f0f0')
        date_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            date_frame,
            text="4. Date Range:",
            font=('Arial', 11, 'bold'),
            anchor='w',
            bg='#f0f0f0',
            fg='#2c3e50'
        ).pack(fill=tk.X, pady=(0, 5))
        
        # Start Date
        start_frame = tk.Frame(date_frame, bg='#f0f0f0')
        start_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(start_frame, text="Start Date:", font=('Arial', 10), width=20, anchor='w', bg='#f0f0f0', fg='#2c3e50').pack(side=tk.LEFT)
        
        if HAS_TKCALENDAR:
            self.start_date_entry = DateEntry(
                start_frame,
                width=12,
                background='darkblue',
                foreground='white',
                borderwidth=2,
                date_pattern='dd/mm/yyyy',
                font=('Arial', 10)
            )
            self.start_date_entry.pack(side=tk.LEFT, padx=5)
        else:
            # Fallback: Use entry with placeholder
            self.start_date_entry = tk.Entry(start_frame, font=('Arial', 10), width=15)
            self.start_date_entry.insert(0, "dd/mm/yyyy")
            self.start_date_entry.config(fg='gray')
            self.start_date_entry.pack(side=tk.LEFT, padx=5)
            self.start_date_entry.bind('<FocusIn>', lambda e: self._on_date_entry_focus_in(self.start_date_entry))
            self.start_date_entry.bind('<FocusOut>', lambda e: self._on_date_entry_focus_out(self.start_date_entry))
        
        # End Date
        end_frame = tk.Frame(date_frame, bg='#f0f0f0')
        end_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(end_frame, text="End Date:", font=('Arial', 10), width=20, anchor='w', bg='#f0f0f0', fg='#2c3e50').pack(side=tk.LEFT)
        
        if HAS_TKCALENDAR:
            self.end_date_entry = DateEntry(
                end_frame,
                width=12,
                background='darkblue',
                foreground='white',
                borderwidth=2,
                date_pattern='dd/mm/yyyy',
                font=('Arial', 10)
            )
            self.end_date_entry.pack(side=tk.LEFT, padx=5)
        else:
            # Fallback: Use entry with placeholder
            self.end_date_entry = tk.Entry(end_frame, font=('Arial', 10), width=15)
            self.end_date_entry.insert(0, "dd/mm/yyyy")
            self.end_date_entry.config(fg='gray')
            self.end_date_entry.pack(side=tk.LEFT, padx=5)
            self.end_date_entry.bind('<FocusIn>', lambda e: self._on_date_entry_focus_in(self.end_date_entry))
            self.end_date_entry.bind('<FocusOut>', lambda e: self._on_date_entry_focus_out(self.end_date_entry))
        
        # Buttons (outside scrollable area, always visible)
        button_frame = tk.Frame(self.dialog, pady=15, bg='#f0f0f0')
        button_frame.pack(fill=tk.X)
        
        generate_btn = tk.Button(
            button_frame,
            text="Generate",
            font=('Arial', 11),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=5,
            command=self._on_generate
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
        
        # Initialize visibility
        self._on_type_change()
    
    def _on_type_change(self):
        """Handle generation type change."""
        if self.generation_type_var.get() == "Weekly":
            # Show week start options
            for widget in self.week_start_frame.winfo_children():
                widget.pack()
        else:
            # Hide week start options
            for widget in self.week_start_frame.winfo_children():
                widget.pack_forget()
            # Re-show the label
            self.week_start_frame.winfo_children()[0].pack(fill=tk.X, pady=(0, 5))
    
    def _on_date_entry_focus_in(self, entry):
        """Handle focus in on date entry (for fallback)."""
        if entry.get() == "dd/mm/yyyy":
            entry.delete(0, tk.END)
            entry.config(fg='black')
    
    def _on_date_entry_focus_out(self, entry):
        """Handle focus out on date entry (for fallback)."""
        if not entry.get().strip():
            entry.insert(0, "dd/mm/yyyy")
            entry.config(fg='gray')
    
    def _on_generate(self):
        """Handle Generate button click."""
        from tkinter import messagebox
        
        # Get dates
        if HAS_TKCALENDAR:
            # Use DateEntry widget
            try:
                start_date = self.start_date_entry.get_date()
                end_date = self.end_date_entry.get_date()
            except Exception as e:
                messagebox.showerror("Error", f"Error reading dates: {e}")
                return
        else:
            # Parse from text entry
            start_date_str = self.start_date_entry.get().strip()
            end_date_str = self.end_date_entry.get().strip()
            
            if not start_date_str or not end_date_str or start_date_str == "dd/mm/yyyy" or end_date_str == "dd/mm/yyyy":
                messagebox.showerror("Error", "Please provide both Start Date and End Date.")
                return
            
            # Parse dates
            try:
                start_date = datetime.strptime(start_date_str, "%d/%m/%Y")
                end_date = datetime.strptime(end_date_str, "%d/%m/%Y")
            except ValueError:
                messagebox.showerror("Error", "Invalid date format. Please use dd/mm/yyyy format.")
                return
        
        if end_date < start_date:
            messagebox.showerror("Error", "End Date must be after Start Date.")
            return
        
        # Get terms per season
        try:
            terms_per_season = int(self.terms_per_season_var.get())
            if terms_per_season < 1 or terms_per_season > 4:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Terms per Season must be between 1 and 4.")
            return
        
        # Build result
        self.result = {
            'cancelled': False,
            'data': {
                'generation_type': self.generation_type_var.get(),
                'week_start': self.week_start_var.get() if self.generation_type_var.get() == "Weekly" else None,
                'terms_per_season': terms_per_season,
                'start_date': start_date,
                'end_date': end_date
            }
        }
        
        self.dialog.destroy()
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        self.result['cancelled'] = True
        self.dialog.destroy()
    
    def show(self) -> Optional[Dict]:
        """Show dialog and return result or None if cancelled."""
        self.dialog.wait_window()
        
        if self.result['cancelled']:
            return None
        
        return self.result['data']


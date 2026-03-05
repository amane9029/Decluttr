import os
import shutil
import pathlib
import datetime
import json
import logging
import threading
import time

import customtkinter as ctk
from tkinter import filedialog, messagebox

# --- Constants & Configuration ---
CONFIG_FILE = "config.json"
LOG_FILE = "cleaner_log.txt"

DEFAULT_CONFIG = {
    "folder_path": "",
    "old_file_days": 30,
    "auto_run": False,
    "first_launch": True
}

FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"],
    "PDFs": [".pdf"],
    "Documents": [".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv"],
    "Installers": [".exe", ".dmg", ".pkg", ".msi"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"]
}

class FolderCleanerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # --- Window Configuration ---
        self.title("Decluttr")
        self.geometry("800x600")
        self.minsize(600, 500)
        
        # --- State Variables ---
        self.config = self.load_config()
        self.is_cleaning = False
        self.dry_run_var = ctk.BooleanVar(value=False)
        self.found_old_files = [] # Tuples of (filepath, checkbox_var)
        
        # --- Setup Logging ---
        # Configure logging to write to file
        logging.basicConfig(
            filename=LOG_FILE,
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # --- Build UI ---
        # Show appropriate screen based on first launch flag
        if self.config.get("first_launch"):
            self.build_welcome_screen()
        else:
            self.build_main_ui()

    # --- Config & Logging Handling ---
    def load_config(self):
        """Loads configuration from config.json or creates it if missing."""
        if not os.path.exists(CONFIG_FILE):
            self.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()
            
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return DEFAULT_CONFIG.copy()

    def save_config(self, config_data=None):
        """Saves current configuration to config.json."""
        if config_data is None:
            config_data = self.config
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config_data, f, indent=4)
        except IOError as e:
            print(f"Error saving config: {e}")

    def write_log(self, message):
        """Writes a message to the file log and updates the UI log window synchronously."""
        logging.info(message)
        # Schedule the UI update on the main thread
        self.after(0, self.update_ui_log, f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

    def update_ui_log(self, formatted_message):
        """Appends formatted message to the UI textbox."""
        if hasattr(self, 'log_textbox'):
            self.log_textbox.configure(state="normal")
            self.log_textbox.insert("end", formatted_message)
            self.log_textbox.see("end")  # Auto-scroll to bottom
            self.log_textbox.configure(state="disabled")

    # --- UI Building Functions ---
    def clear_window(self):
        """Destroys all child widgets in the main window."""
        for widget in self.winfo_children():
            widget.destroy()

    def build_welcome_screen(self):
        """Builds the First Launch experience screen."""
        self.clear_window()
        
        welcome_frame = ctk.CTkFrame(self, fg_color="transparent")
        welcome_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title_label = ctk.CTkLabel(
            welcome_frame, 
            text="Welcome! Let's get started", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=(0, 10))
        
        desc_label = ctk.CTkLabel(
            welcome_frame, 
            text="This app automatically organizes and cleans your folders.\nPlease select a folder to begin organizing.",
            font=ctk.CTkFont(size=14)
        )
        desc_label.pack(pady=(0, 30))
        
        select_btn = ctk.CTkButton(
            welcome_frame, 
            text="Select Folder", 
            font=ctk.CTkFont(size=16),
            height=40,
            command=self.initial_folder_selection
        )
        select_btn.pack()

    def initial_folder_selection(self):
        """Handles folder selection during first launch, updates config, and proceeds to main UI."""
        folder = filedialog.askdirectory(title="Select folder to organize")
        if folder:
            self.config["folder_path"] = folder
            self.config["first_launch"] = False
            self.save_config()
            self.build_main_ui()

    def select_folder(self):
        """Opens folder picker to change the main target folder."""
        folder = filedialog.askdirectory(title="Select folder to organize", initialdir=self.config.get("folder_path", ""))
        if folder:
            self.config["folder_path"] = folder
            self.save_config()
            self.folder_path_label.configure(text=folder)
            self.write_log(f"Selected new folder: {folder}")

    def build_main_ui(self):
        """Constructs the primary application interface."""
        self.clear_window()
        
        # --- Main Layout Frames ---
        self.top_frame = ctk.CTkFrame(self, height=60, fg_color="transparent")
        self.top_frame.pack(fill="x", padx=20, pady=20)
        
        self.center_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.center_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        self.bottom_frame = ctk.CTkFrame(self, height=30, fg_color="transparent")
        self.bottom_frame.pack(fill="x", padx=20, pady=(0, 10))

        # --- Top Section ---
        label_frame = ctk.CTkFrame(self.top_frame, fg_color="transparent")
        label_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(label_frame, text="Selected Folder:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 10))
        
        folder_text = self.config.get("folder_path", "No Folder Selected")
        self.folder_path_label = ctk.CTkLabel(label_frame, text=folder_text, text_color="gray")
        self.folder_path_label.pack(side="left")
        
        change_btn = ctk.CTkButton(self.top_frame, text="Change Folder", width=120, command=self.select_folder)
        change_btn.pack(side="left", padx=10)
        
        settings_btn = ctk.CTkButton(self.top_frame, text="Settings ⚙️", width=100, fg_color="gray", hover_color="#555555", command=self.open_settings_panel)
        settings_btn.pack(side="right")

        # --- Center Section Controls ---
        controls_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        controls_frame.pack(pady=10)
        
        self.clean_btn = ctk.CTkButton(
            controls_frame, 
            text="Clean Now", 
            font=ctk.CTkFont(size=20, weight="bold"),
            height=50,
            width=200,
            command=self.start_cleaning
        )
        self.clean_btn.pack(pady=(0, 15))
        
        self.dry_run_switch = ctk.CTkSwitch(
            controls_frame, 
            text="Dry Run Mode (Simulate Only)", 
            variable=self.dry_run_var
        )
        self.dry_run_switch.pack()

        # --- Live Log Window ---
        log_label = ctk.CTkLabel(self.center_frame, text="Activity Log", font=ctk.CTkFont(weight="bold"))
        log_label.pack(anchor="w", pady=(10, 0))
        
        self.log_textbox = ctk.CTkTextbox(self.center_frame, wrap="word", state="disabled")
        self.log_textbox.pack(fill="both", expand=True, pady=(5, 0))

        # --- Bottom Section ---
        self.status_label = ctk.CTkLabel(self.bottom_frame, text="Last Cleaned: Never", text_color="gray")
        self.status_label.pack(side="left")

    def open_settings_panel(self):
        """Opens a Toplevel window for configuration settings."""
        settings_win = ctk.CTkToplevel(self)
        settings_win.title("Settings")
        settings_win.geometry("400x300")
        settings_win.attributes("-topmost", True)
        settings_win.grab_set() # Make modal
        
        ctk.CTkLabel(settings_win, text="Settings", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Folder Path setting
        fp_frame = ctk.CTkFrame(settings_win, fg_color="transparent")
        fp_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(fp_frame, text="Target Folder:").pack(side="left")
        change_fp_btn = ctk.CTkButton(fp_frame, text="Change", width=80, command=self.select_folder)
        change_fp_btn.pack(side="right")

        # Threshold Setting
        thresh_frame = ctk.CTkFrame(settings_win, fg_color="transparent")
        thresh_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(thresh_frame, text="Old file threshold (days):").pack(side="left")
        
        days_var = ctk.StringVar(value=str(self.config.get("old_file_days", 30)))
        days_entry = ctk.CTkEntry(thresh_frame, textvariable=days_var, width=60)
        days_entry.pack(side="right")
        
        # Auto-run Setting
        auto_run_var = ctk.BooleanVar(value=self.config.get("auto_run", False))
        ctk.CTkSwitch(settings_win, text="Run on startup (TBD)", variable=auto_run_var, state="disabled").pack(pady=10)
        
        def save_and_close():
            try:
                days = int(days_var.get())
                if days < 1:
                    days = 1
                self.config["old_file_days"] = days
            except ValueError:
                pass # ignore invalid input
                
            self.config["auto_run"] = auto_run_var.get()
            self.save_config()
            self.write_log(f"Settings updated. Old file threshold: {self.config['old_file_days']} days.")
            settings_win.destroy()
            
        ctk.CTkButton(settings_win, text="Save Settings", command=save_and_close).pack(pady=20)

    # --- Core Sorting Logic ---
    def start_cleaning(self):
        """Initiates the cleaning process in a background thread."""
        folder = self.config.get("folder_path")
        if not folder or not os.path.isdir(folder):
            self.write_log("ERROR: Invalid folder selected.")
            return
            
        if self.is_cleaning:
            return
            
        self.is_cleaning = True
        self.clean_btn.configure(state="disabled", text="Cleaning...")
        self.write_log(f"--- Started Cleaning: {folder} ---")
        if self.dry_run_var.get():
            self.write_log("-> DRY RUN MODE ENABLED. No files will be moved.")
            
        # Run sorting logic in background to keep UI responsive
        threading.Thread(target=self.run_cleaning_process, daemon=True).start()

    def run_cleaning_process(self):
        """The main threaded logic that sorts and then checks for old files."""
        try:
            self.sort_files()
            self.detect_old_files()
        except Exception as e:
            self.write_log(f"ERROR: Exception during cleaning: {e}")
        finally:
            self.after(0, self.finish_cleaning_process)

    def finish_cleaning_process(self):
        """Cleans up UI state after thread completes."""
        self.is_cleaning = False
        self.clean_btn.configure(state="normal", text="Clean Now")
        
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status_label.configure(text=f"Last Cleaned: {now_str}")
        self.write_log("--- Finished Cleaning ---")

    def sort_files(self):
        """Scans the target directory and moves items into categorized subfolders."""
        base_dir = pathlib.Path(self.config["folder_path"])
        dry_run = self.dry_run_var.get()
        
        # Retrieve all direct children of base_dir
        for item in base_dir.iterdir():
            if item.is_file():
                ext = item.suffix.lower()
                target_category_name = "Others"
                
                # Determine category
                for category, extensions in FILE_CATEGORIES.items():
                    if ext in extensions:
                        target_category_name = category
                        break
                        
                target_dir = base_dir / target_category_name
                
                # Check if it's already sorted into the correct subfolder - this only applies if sorting deep but we only iterate iterdir()
                # Actually, files in the root dir belong in these folders.
                
                if not dry_run and not target_dir.exists():
                    target_dir.mkdir(parents=True, exist_ok=True)
                    
                target_path = self.handle_duplicates(item, target_dir)
                
                if not dry_run:
                    shutil.move(str(item), str(target_path))
                    self.write_log(f"MOVED {item.name} → {target_category_name}/")
                else:
                    self.write_log(f"[DRY RUN] Would move {item.name} → {target_category_name}/{target_path.name}")

    def handle_duplicates(self, source_file: pathlib.Path, dest_dir: pathlib.Path) -> pathlib.Path:
        """Determines the correct destination path appending '_N' if filename already exists."""
        target_path = dest_dir / source_file.name
        
        if not target_path.exists():
            return target_path
            
        # File exists, generate a unique name
        self.write_log(f"Found duplicate file name for {source_file.name}")
        counter = 1
        while True:
            new_name = f"{source_file.stem}_{counter}{source_file.suffix}"
            test_path = dest_dir / new_name
            if not test_path.exists():
                return test_path
            counter += 1

    # --- Old File Detection ---
    def detect_old_files(self):
        """Scans organized folders for files exceeding the age threshold."""
        base_dir = pathlib.Path(self.config["folder_path"])
        days_threshold = self.config.get("old_file_days", 30)
        threshold_delta = datetime.timedelta(days=days_threshold)
        now = datetime.datetime.now()
        
        old_files = []
        
        # Scan subfolders corresponding to categories
        all_categories = list(FILE_CATEGORIES.keys()) + ["Others"]
        for cat in all_categories:
            cat_dir = base_dir / cat
            if cat_dir.is_dir():
                for item in cat_dir.rglob('*'):
                    if item.is_file():
                        # Get modification time
                        mtime = datetime.datetime.fromtimestamp(item.stat().st_mtime)
                        if now - mtime > threshold_delta:
                            old_files.append(item)
                            
        if old_files:
            self.write_log(f"Found {len(old_files)} files older than {days_threshold} days.")
            self.after(0, self.show_old_files_popup, old_files)

    def show_old_files_popup(self, old_files):
        """Shows an interactive popup window for users to optionally delete old files."""
        if not old_files:
            return
            
        popup = ctk.CTkToplevel(self)
        popup.title("Review Old Files")
        popup.geometry("600x500")
        popup.attributes("-topmost", True)
        
        ctk.CTkLabel(
            popup, 
            text=f"Found {len(old_files)} old files. Select to delete:", 
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=15)
        
        # Scrollable frame for checkboxes
        scroll_frame = ctk.CTkScrollableFrame(popup, width=500, height=350)
        scroll_frame.pack(pady=10, fill="both", expand=True, padx=20)
        
        self.found_old_files = [] # Reset state
        
        for file_path in old_files:
            # Show path relative to the base directory for cleaner UI
            base_dir = pathlib.Path(self.config["folder_path"])
            try:
                rel_path = file_path.relative_to(base_dir)
            except ValueError:
                rel_path = file_path.name
                
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(scroll_frame, text=str(rel_path), variable=var)
            cb.pack(anchor="w", pady=2)
            self.found_old_files.append((file_path, var))
            
        # Action Buttons
        btn_frame = ctk.CTkFrame(popup, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        def execute_deletion():
            self.delete_selected_files()
            popup.destroy()
            
        def select_all():
            for _, var in self.found_old_files:
                var.set(True)
                
        ctk.CTkButton(btn_frame, text="Select All", width=100, fg_color="gray", command=select_all).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Delete Selected", width=150, fg_color="#c93434", hover_color="#9e2a2a", command=execute_deletion).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", width=100, fg_color="transparent", border_width=1, command=popup.destroy).pack(side="left", padx=10)

    def delete_selected_files(self):
        """Deletes files selected in the old files popup."""
        dry_run = self.dry_run_var.get()
        deleted_count = 0
        
        for file_path, var in self.found_old_files:
            if var.get():
                if not dry_run:
                    try:
                        file_path.unlink()
                        short_path = file_path.name
                        self.write_log(f"DELETED {short_path}")
                        deleted_count += 1
                    except Exception as e:
                        self.write_log(f"ERROR: Failed to delete {file_path.name}: {e}")
                else:
                    self.write_log(f"[DRY RUN] Would delete old file {file_path.name}")
                    deleted_count += 1
                    
        if deleted_count > 0:
            self.write_log(f"Deletion complete. Processed {deleted_count} files.")

if __name__ == "__main__":
    ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
    ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"
    
    app = FolderCleanerApp()
    app.mainloop()

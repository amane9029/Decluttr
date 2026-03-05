# Folder Cleaner

A Python desktop application built with CustomTkinter that automatically organizes files in a selected directory into respective subfolders based on file extensions.

## Features
- **Modern UI**: Dark-mode friendly, clean UI powered by CustomTkinter.
- **Smart Sorting**: Organizes files into standard folders (Images, PDFs, Documents, Videos, Installers, Archives, Others).
- **Duplicate Handling**: Automatically renames files if a collision occurs.
- **Dry Run Mode**: A toggle to preview organizational actions without actually moving files.
- **Old File Deletion**: Scans organized folders for files older than a user-configured threshold (default 30 days) and allows for selective interactive deletion.
- **Live Logging**: Real-time action logs visible directly in the application UI, mirroring to a persistent `cleaner_log.txt`.
- **First Launch Experience**: A welcome screen to familiarize users with picking their first directory.
- **Cross-Platform**: Designed to work on Windows, macOS, and Linux using default Python libraries (`os`, `shutil`, `pathlib`).

## Requirements
- Python 3.8+
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)

## Installation & Setup
1. Initialize a virtual environment (optional but recommended).
2. Install dependencies:
   ```bash
   pip install customtkinter
   ```
3. Run the application:
   ```bash
   python app.py
   ```

## Configuration
The application automatically creates a `config.json` file in the same directory upon first launch containing:
- `folder_path`: The directory designated for cleaning.
- `old_file_days`: The age threshold for detecting old files.
- `auto_run`: (Reserved for future startup logic).
- `first_launch`: Boolean to display the welcome screen.

## Project Structure
- `app.py`: The main program containing UI logic and file sorting background processes.
- `config.json`: The generated configuration file.
- `cleaner_log.txt`: The persistent execution log generated upon app activities.

## Recent Changes
- Initial implementation of the application.
- Added README.md per user request.

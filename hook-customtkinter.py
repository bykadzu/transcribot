"""
PyInstaller hook for CustomTkinter
Ensures all CustomTkinter assets and themes are included
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collect all data files from customtkinter package
datas = collect_data_files('customtkinter')

# Collect all submodules
hiddenimports = collect_submodules('customtkinter')

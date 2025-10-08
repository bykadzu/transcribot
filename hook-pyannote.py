"""
PyInstaller hook for pyannote.audio
Ensures all pyannote models and dependencies are included
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collect all data files from pyannote.audio package
datas = collect_data_files('pyannote.audio')
datas += collect_data_files('pyannote.core')

# Collect all submodules
hiddenimports = collect_submodules('pyannote.audio')
hiddenimports += collect_submodules('pyannote.core')
hiddenimports += collect_submodules('pyannote.database')
hiddenimports += collect_submodules('pyannote.metrics')

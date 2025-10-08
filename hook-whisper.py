"""
PyInstaller hook for OpenAI Whisper
Ensures all Whisper models and assets are included
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Collect all data files from whisper package
datas = collect_data_files('whisper')

# Collect all submodules
hiddenimports = collect_submodules('whisper')

# Add additional hidden imports
hiddenimports += [
    'whisper.model',
    'whisper.audio',
    'whisper.decoding',
    'whisper.timing',
    'whisper.tokenizer',
]

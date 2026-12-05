# -*- mode: python ; coding: utf-8 -*-
"""快速打包 spec：不含模型，只打主程序 exe。"""
from pathlib import Path

ROOT = Path(SPECPATH)

a = Analysis(
    ["main.py"],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "assets"), "assets"),
    ],
    hiddenimports=[
        "PyQt6.QtMultimedia", "PyQt6.QtMultimediaWidgets",
        "PyQt6.QtWebEngineWidgets", "PyQt6.QtWebEngineCore",
        "PyQt6.QtWebEngineQuick", "PyQt6.QtWebChannel", "PyQt6.QtPrintSupport",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["torch", "tensorflow", "matplotlib", "numpy", "pandas"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz, a.scripts,
    [],
    exclude_binaries=True,
    name="IN-code",
    icon=str(ROOT / "assets" / "app.ico"),
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe, a.binaries, a.datas,
    strip=False, upx=False,
    name="IN-code-quick",
)

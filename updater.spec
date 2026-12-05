# -*- mode: python ; coding: utf-8 -*-
"""updater 独立打包 spec：onefile 模式，单个 exe 无依赖。"""
from pathlib import Path

ROOT = Path(SPECPATH)

a = Analysis(
    ["core/updater_gui.py"],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[],
    hiddenimports=[
        "PyQt6.QtCore", "PyQt6.QtWidgets",
        "core.updater",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["torch", "tensorflow", "matplotlib", "numpy", "pandas"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz, a.scripts,
    a.binaries, a.datas,
    [],
    name="updater",
    icon=str(ROOT / "assets" / "app.ico"),
    console=False,
    disable_windowed_traceback=False,
    onefile=True,
)

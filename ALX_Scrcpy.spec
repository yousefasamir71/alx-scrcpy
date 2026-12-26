# -*- mode: python ; coding: utf-8 -*-
import glob
import os

# Optional: if a local 'scrcpy' or 'scrcpy-win64-*' folder exists, bundle it automatically
extra_datas = [('assets/icon.ico', 'assets')]
for candidate in ['scrcpy', *sorted(glob.glob('scrcpy-win64-*'), reverse=True)]:
    if os.path.isdir(candidate):
        extra_datas.append((candidate, 'scrcpy'))
        break

a = Analysis(
    ['alx_scrcpy.py'],
    pathex=[],
    binaries=[],
    datas=extra_datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ALX_Scrcpy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/icon.ico'],
)

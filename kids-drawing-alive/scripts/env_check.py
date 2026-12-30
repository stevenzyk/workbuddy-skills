#!/usr/bin/env python3
"""Environment check and resilient dependency installer for kids-drawing-alive."""

from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# Ensure UTF-8 JSON output on Windows GBK/CP1252 consoles
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

CORE_MODULES = [
    ("PIL", "pillow>=10.0.0"),
    ("numpy", "numpy>=1.24.0"),
    ("cv2", "opencv-python-headless>=4.8.0"),
]

OPTIONAL_MODULES = [
    ("edge_tts", "edge-tts>=7.0.0"),
]

FFMPEG_PIP_SPEC = "imageio-ffmpeg>=0.4.9"
TSINGHUA_PYPI_MIRROR = "https://pypi.tuna.tsinghua.edu.cn/simple"


def find_ffmpeg() -> str | None:
    """Return path to ffmpeg executable via system PATH or imageio-ffmpeg."""
    sys_ffmpeg = shutil.which("ffmpeg")
    if sys_ffmpeg:
        return sys_ffmpeg
    try:
        import imageio_ffmpeg

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass
    return None


def _run_pip_install(packages: list[str], extra_args: list[str] | None = None, timeout: int = 120) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pip", "install", "--quiet", "--timeout", "60"]
    if extra_args:
        cmd.extend(extra_args)
    cmd.extend(packages)
    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if res.returncode == 0:
            return True, ""
        return False, (res.stderr or res.stdout or "").strip()
    except subprocess.TimeoutExpired:
        return False, f"pip install timed out after {timeout}s"
    except OSError as exc:
        return False, str(exc)


def _install_packages_resilient(packages: list[str]) -> tuple[bool, str]:
    """Install pip packages with Tsinghua mirror fallback and PEP 668 --user retry."""
    if not packages:
        return True, ""

    attempts: list[tuple[str, list[str]]] = [
        ("default PyPI", []),
        ("Tsinghua mirror", ["-i", TSINGHUA_PYPI_MIRROR]),
    ]
    last_err = ""
    for label, args in attempts:
        ok, err = _run_pip_install(packages, extra_args=args)
        if ok:
            return True, ""
        last_err = f"[{label}] {err}"
        if "externally-managed-environment" in err.lower():
            ok_user, err_user = _run_pip_install(packages, extra_args=args + ["--user"])
            if ok_user:
                return True, ""
            return (
                False,
                "检测到 PEP 668 系统受管 Python 环境，自动安装失败。"
                f"请先创建并激活虚拟环境（venv）后再运行，或手动执行 pip install --break-system-packages {' '.join(packages)}。"
                f" 原始错误：{err_user}",
            )
    return False, last_err


def check_dependencies(auto_install: bool = False) -> dict:
    missing_core: list[str] = []
    missing_optional: list[str] = []
    status: dict[str, str] = {}
    optional_status: dict[str, str] = {}

    for mod_name, pip_spec in CORE_MODULES:
        try:
            importlib.import_module(mod_name)
            status[mod_name] = "ok"
        except ImportError:
            status[mod_name] = "missing"
            missing_core.append(pip_spec)

    ffmpeg_path = find_ffmpeg()
    if ffmpeg_path is None:
        missing_core.append(FFMPEG_PIP_SPEC)

    for mod_name, pip_spec in OPTIONAL_MODULES:
        try:
            importlib.import_module(mod_name)
            optional_status[mod_name] = "ok"
        except ImportError:
            optional_status[mod_name] = "missing"
            missing_optional.append(pip_spec)

    installed_now: list[str] = []
    install_error: str | None = None
    optional_error: str | None = None

    if missing_core and auto_install:
        ok_core, err_core = _install_packages_resilient(missing_core)
        if not ok_core:
            install_error = err_core
        for mod_name, pip_spec in CORE_MODULES:
            try:
                importlib.import_module(mod_name)
                status[mod_name] = "ok"
                if pip_spec in missing_core:
                    installed_now.append(pip_spec)
            except ImportError:
                status[mod_name] = "missing"
        ffmpeg_path = find_ffmpeg()
        if ffmpeg_path and FFMPEG_PIP_SPEC in missing_core:
            installed_now.append(FFMPEG_PIP_SPEC)

    # Optional packages never block ok=True because offline soundtrack+subtitle fallback exists
    if missing_optional and auto_install:
        ok_opt, err_opt = _install_packages_resilient(missing_optional)
        if not ok_opt:
            optional_error = err_opt
        for mod_name, pip_spec in OPTIONAL_MODULES:
            try:
                importlib.import_module(mod_name)
                optional_status[mod_name] = "ok"
                if pip_spec in missing_optional:
                    installed_now.append(pip_spec)
            except ImportError:
                optional_status[mod_name] = "missing"

    all_ok = all(v == "ok" for v in status.values()) and ffmpeg_path is not None
    return {
        "ok": all_ok,
        "python": sys.version.split()[0],
        "modules": status,
        "optional_modules": optional_status,
        "installed_now": installed_now,
        "ffmpeg": ffmpeg_path,
        "error": install_error,
        "optional_error": optional_error,
    }


def main():
    auto_install = "--install" in sys.argv
    result = check_dependencies(auto_install=auto_install)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()

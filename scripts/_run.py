"""Tiện ích chung cho các script số liệu.

Mỗi script khai báo `build_commands(quick) -> list[list[str]]` (để test kiểm được dòng lệnh mà không chạy thật)
và gọi `main_for(...)`. Cờ chung:
    --quick    chạy rất ít ván/iteration, ghi vào thư mục _quick/ (đã ignore) – để thử máy chạy được
    --dry-run  chỉ in lệnh, không chạy
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, List, Optional, Sequence

ROOT = Path(__file__).resolve().parent.parent  # gốc repo Bai2
QUICK_DIR = "_quick"


def base(quick: bool) -> str:
    """Thư mục gốc cho output: '' (repo) hoặc '_quick/'. Trả chuỗi tương đối kết thúc bằng '/' nếu khác rỗng."""
    return f"{QUICK_DIR}/" if quick else ""


def py(*args: str) -> List[str]:
    """Dòng lệnh gọi đúng trình thông dịch Python đang chạy script."""
    return [sys.executable, *args]


def child_env() -> dict:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"  # tránh lỗi in tiếng Việt trên console cp1252
    return env


def ensure_dirs(quick: bool) -> None:
    for sub in ("data", "figures", "tables"):
        (ROOT / base(quick) / sub).mkdir(parents=True, exist_ok=True)


def show(cmd: Sequence[str]) -> str:
    shown = ["python" if part == sys.executable else part for part in cmd]
    return " ".join(f'"{p}"' if " " in p else p for p in shown)


def run_one(cmd: Sequence[str], capture: bool = False) -> subprocess.CompletedProcess:
    print(f"$ {show(cmd)}", flush=True)
    start = time.perf_counter()
    result = subprocess.run(list(cmd), cwd=ROOT, env=child_env(), text=True, encoding="utf-8",
                            capture_output=capture)
    print(f"  → mã thoát {result.returncode}, {time.perf_counter() - start:.1f} s", flush=True)
    return result


def run_parallel(cmds: Sequence[Sequence[str]], workers: int) -> List[int]:
    """Chạy song song nhiều lệnh (mỗi lệnh một tiến trình con). Output của các lệnh có thể xen nhau."""
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return [r.returncode for r in pool.map(run_one, cmds)]


def parser(description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--quick", action="store_true", help="thử nhanh, ghi vào _quick/")
    p.add_argument("--dry-run", action="store_true", help="chỉ in lệnh, không chạy")
    return p


def main_for(description: str, build_commands: Callable[[bool], List[List[str]]],
             argv: Optional[Sequence[str]] = None, parallel: int = 1) -> int:
    """Main dùng chung: dựng lệnh, in, chạy (tuần tự hoặc song song), trả mã thoát lớn nhất."""
    args = parser(description).parse_args(argv)
    cmds = build_commands(args.quick)
    if args.dry_run:
        for cmd in cmds:
            print(show(cmd))
        return 0
    ensure_dirs(args.quick)
    start = time.perf_counter()
    codes = run_parallel(cmds, parallel) if parallel > 1 else [run_one(c).returncode for c in cmds]
    print(f"Xong {len(cmds)} lệnh trong {time.perf_counter() - start:.1f} s; mã thoát: {codes}")
    return max(codes) if codes else 0

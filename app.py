# app.py
# Upgraded Flask checklist:
# - Click anywhere on a row to toggle (checkbox still works)
# - Collapse/Expand all chapters
# - Search filter
# - Per-chapter progress + overall progress
# - "Check all visible" / "Uncheck all visible"
# - A bit more color (still readable)
# - Persists state in SQLite (course_checklist.db)
#
# Run:
#   pip install flask
#   python app.py
# Then:
#   http://localhost:5010

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from flask import Flask, jsonify, render_template_string, request

APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DB_PATH", str(APP_DIR / "course_checklist.db")))

app = Flask(__name__)


@dataclass(frozen=True)
class Item:
    code: str   # e.g. "03-04"
    title: str
    ts: str     # display timestamp
    url: str    # timestamp link


ITEMS: List[Item] = [
    Item("00-00", "Introduction", "00:00:00", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=0s"),

    Item("01-00", "Terminal and Finder", "00:05:17", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=317s"),
    Item("01-01", "Basic File Manipulation", "00:12:22", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=742s"),
    Item("01-02", "Hidden Files", "00:19:51", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=1191s"),
    Item("01-03", "Searching in Files", "00:23:36", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=1416s"),
    Item("01-04", "Paging Files", "00:33:31", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=2011s"),

    Item("02-00", "Man Pages", "00:36:53", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=2213s"),
    Item("02-01", "Programs and Commands", "00:47:08", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=2828s"),
    Item("02-02", "Basic Variables", "00:51:48", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=3108s"),
    Item("02-03", "vim Crash Course", "00:56:31", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=3391s"),
    Item("02-04", "File Permissions", "01:05:39", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=3939s"),

    Item("03-00", "Finally Scripting", "01:09:55", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=4195s"),
    Item("03-01", "User Input", "01:15:38", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=4538s"),
    Item("03-02", "Functions", "01:23:06", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=4986s"),
    Item("03-03", "Conditionals", "01:29:21", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=5361s"),
    Item("03-04", "For Loops", "01:38:47", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=5927s"),
    Item("03-05", "Input / Output", "01:42:10", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=6130s"),
    Item("03-06", "Chapter 3 Recap", "01:51:23", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=6683s"),

    Item("04-00", "Case Statements", "01:58:47", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=7127s"),
    Item("04-01", "Indexed Arrays", "02:06:53", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=7613s"),
    Item("04-02", "Associative Arrays", "02:19:20", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=8360s"),
    Item("04-03", "IFS Variable", "02:24:56", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=8696s"),
    Item("04-04", "Command Substitution", "02:29:00", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=8940s"),
    Item("04-05", "Arithmetic Expression", "02:39:45", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=9585s"),
    Item("04-06", "Process Substitution", "02:53:03", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=10383s"),
    Item("04-07", "Chapter 4 Recap", "03:04:21", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=11061s"),

    Item("05-00", "cut and tr", "03:13:44", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=11624s"),
    Item("05-01", "sed, awk, and grep", "03:18:06", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=11886s"),
    Item("05-02", "Find Command", "03:35:04", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=12904s"),

    Item("06-00", "Bash Arguments", "03:41:38", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=13298s"),
    Item("06-01", "Pipe Status", "03:51:30", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=13890s"),
    Item("06-02", "Timing Commands", "03:56:27", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=14187s"),

    Item("07-00", "Sourcing Code", "04:00:41", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=14441s"),
    Item("07-01", "Curlies vs. Parens", "04:10:48", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=15048s"),
    Item("07-02", "Return vs. Output", "04:15:36", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=15336s"),
    Item("07-03", "Chapter 7 Recap", "04:22:12", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=15732s"),

    Item("08-00", "Parameter Expansion", "04:26:50", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=16010s"),
    Item("08-01", "Array Expansion", "04:40:41", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=16841s"),

    Item("09-00", "Basic Globbing", "04:44:13", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=17053s"),
    Item("09-01", "Extended Globbing", "04:48:00", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=17280s"),
    Item("09-02", "Glob Shell Options", "04:53:28", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=17608s"),

    Item("10-00", "Brace Expansion", "05:01:05", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=18065s"),
    Item("10-01", "Braces and Globbing", "05:05:03", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=18303s"),
    Item("10-02", "Numeric Brace Expansion", "05:08:21", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=18501s"),

    Item("11-00", "Understanding printf", "05:13:35", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=18815s"),
    Item("11-01", "Date Formatting", "05:23:29", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=19409s"),
    Item("11-02", "Regular Expressions", "05:28:36", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=19716s"),
    Item("11-03", "Using mapfile", "05:36:15", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=20175s"),

    Item("12-00", "Brackets vs. Test", "05:41:33", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=20493s"),
    Item("12-01", "Special Strings", "05:48:36", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=20916s"),

    Item("13-00", "Trap Signals", "05:52:07", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=21127s"),
    Item("13-01", "Named Pipes", "05:58:27", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=21507s"),

    Item("14-00", "Color Output", "06:06:39", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=21999s"),
    Item("14-01", "Cursor Commands", "06:23:30", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=23010s"),
    Item("14-02", "Is a TTY", "06:29:41", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=23381s"),

    Item("15-00", "PS1 Variable", "06:35:54", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=23754s"),
    Item("15-01", "Customizing Bash", "06:47:12", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=24432s"),
    Item("15-02", "Readline Shortcuts", "06:56:33", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=24993s"),

    Item("16-00", "Pitfall: ls", "07:00:10", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=25210s"),
    Item("16-01", "Aliases with Arguments", "07:04:04", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=25444s"),
    Item("16-02", "Pitfall: String Length", "07:06:48", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=25608s"),

    Item("17-00", "Forkbomb", "07:08:55", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=25735s"),

    Item("18-00", "Credits", "07:18:10", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=26290s"),
    Item("19-00", "Bonus Debugging Session", "07:18:49", "https://www.youtube.com/watch?v=Sx9zG7wa4FA&t=26329s"),
]


def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with db_connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checklist (
                code TEXT PRIMARY KEY,
                checked INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.executemany(
            "INSERT OR IGNORE INTO checklist (code, checked) VALUES (?, 0)",
            [(it.code,) for it in ITEMS],
        )


def get_checked_map() -> Dict[str, bool]:
    with db_connect() as conn:
        rows = conn.execute("SELECT code, checked FROM checklist").fetchall()
    return {r["code"]: bool(r["checked"]) for r in rows}


def set_checked(code: str, checked: bool) -> None:
    with db_connect() as conn:
        conn.execute(
            "INSERT INTO checklist (code, checked) VALUES (?, ?) "
            "ON CONFLICT(code) DO UPDATE SET checked=excluded.checked",
            (code, 1 if checked else 0),
        )


def set_many(codes: List[str], checked: bool) -> None:
    with db_connect() as conn:
        conn.executemany(
            "INSERT INTO checklist (code, checked) VALUES (?, ?) "
            "ON CONFLICT(code) DO UPDATE SET checked=excluded.checked",
            [(c, 1 if checked else 0) for c in codes],
        )


def group_by_chapter(items: List[Item]) -> List[Tuple[str, List[Item]]]:
    grouped: Dict[str, List[Item]] = {}
    order: List[str] = []
    for it in items:
        ch = it.code.split("-")[0]
        if ch not in grouped:
            grouped[ch] = []
            order.append(ch)
        grouped[ch].append(it)
    return [(ch, grouped[ch]) for ch in order]


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Bash Course Checklist</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;700;800&family=Space+Grotesk:wght@600;700&display=swap');

    :root{
      --bg: #f3f8ff;
      --bg2: #e8f4ff;
      --panel: rgba(255,255,255,0.82);
      --panel2: rgba(255,255,255,0.72);
      --text: #22304f;
      --muted: #5c6785;
      --border: rgba(89,106,154,0.25);
      --accent: #2f7cf6;
      --accent2: #06b6c9;
      --good: #27b67a;
      --warn: #d99a2b;
      --bad:  #dd5c5c;
      --shadow: 0 16px 34px rgba(80, 97, 141, 0.16);
    }

    body[data-theme="ocean"]{
      --bg: #eef7ff;
      --bg2: #e5f3ff;
      --accent: #2563eb;
      --accent2: #0891b2;
      --good: #1ca56f;
      --warn: #d49a2a;
      --bad: #d75f4d;
    }

    body[data-theme="forest"]{
      --bg: #f2faf4;
      --bg2: #e9f8ef;
      --accent: #1f9d72;
      --accent2: #1d7d86;
      --good: #169164;
      --warn: #c7882f;
      --bad: #cd5c4e;
    }

    body[data-theme="amber"]{
      --bg: #fff8ee;
      --bg2: #fff1de;
      --accent: #c97a28;
      --accent2: #2a8ea1;
      --good: #2e9d67;
      --warn: #b87e1f;
      --bad: #c85656;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: "Nunito", "Avenir Next", "Trebuchet MS", sans-serif;
      color: var(--text);
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
      background:
        radial-gradient(1200px 850px at -10% 0%, rgba(47, 124, 246, 0.20), transparent 60%),
        radial-gradient(900px 640px at 95% 15%, rgba(6, 182, 201, 0.18), transparent 64%),
        radial-gradient(980px 760px at 40% 120%, rgba(39, 182, 122, 0.13), transparent 62%),
        linear-gradient(135deg, var(--bg), var(--bg2));
    }

    .wrap { max-width: 1100px; margin: 0 auto; padding: 24px 24px 30px; }
    h1 {
      margin: 0 0 6px 0;
      font-family: "Space Grotesk", "Nunito", sans-serif;
      font-size: clamp(22px, 3vw, 30px);
      line-height: 1.1;
      letter-spacing: 0.2px;
      color: #1d2842;
    }
    .sub { margin: 0; color: var(--muted); font-size: 14px; line-height: 1.35; max-width: 52ch; }

    .top {
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
      margin-bottom: 14px;
    }

    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: clamp(14px, 2.2vw, 20px);
      box-shadow: var(--shadow);
      backdrop-filter: blur(8px);
    }

    .toolbar {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
    }

    .left, .right {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }

    .toolbar.compact{
      margin-top: 14px;
    }

    input[type="search"]{
      width: min(450px, 80vw);
      padding: 11px 13px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.9);
      color: var(--text);
      outline: none;
      font-size: 14px;
      font-weight: 700;
    }

    input[type="search"]::placeholder{ color: #8a95af; }
    input[type="search"]:focus,
    select:focus{
      border-color: color-mix(in oklab, var(--accent), white 30%);
      box-shadow: 0 0 0 3px color-mix(in oklab, var(--accent), transparent 78%);
    }

    select{
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.92);
      color: var(--text);
      border-radius: 12px;
      padding: 9px 10px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
    }

    button{
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.88);
      color: var(--text);
      padding: 10px 12px;
      border-radius: 12px;
      cursor: pointer;
      user-select: none;
      font-weight: 700;
      letter-spacing: 0.1px;
      transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
    }

    button:hover{
      border-color: color-mix(in oklab, var(--accent), white 28%);
      box-shadow: 0 10px 18px rgba(87, 99, 146, 0.14);
      transform: translateY(-1px);
    }

    button:active{ transform: translateY(1px); }

    .primary{
      border-color: color-mix(in oklab, var(--accent), white 40%);
      background: linear-gradient(
        135deg,
        color-mix(in oklab, var(--accent), white 78%),
        color-mix(in oklab, var(--accent2), white 80%)
      );
    }

    .danger{
      border-color: color-mix(in oklab, var(--bad), white 34%);
      background: color-mix(in oklab, var(--bad), white 86%);
    }

    .good{
      border-color: color-mix(in oklab, var(--good), white 34%);
      background: color-mix(in oklab, var(--good), white 88%);
    }

    .progressRow{
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 12px;
      align-items: center;
      margin-top: 10px;
    }

    .bar{
      height: 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      overflow: hidden;
      background: rgba(255,255,255,0.7);
    }

    .bar > div{
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, var(--accent), var(--accent2));
      transition: width 0.25s ease;
    }

    .stats{
      color: var(--muted);
      font-size: 14px;
      white-space: nowrap;
      font-weight: 700;
    }

    details{
      border: 1px solid var(--border);
      border-radius: 15px;
      background: var(--panel2);
      margin: 14px 0;
      overflow: hidden;
      box-shadow: 0 8px 24px rgba(105, 119, 163, 0.1);
    }

    summary{
      list-style: none;
      cursor: pointer;
      padding: 13px 15px;
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: center;
      gap: 12px;
      user-select: none;
      background: rgba(255,255,255,0.65);
      transition: background 0.2s ease;
    }
    summary:hover{ background: rgba(255,255,255,0.85); }

    summary::-webkit-details-marker { display:none; }

    .chapterTitle{
      display:flex;
      gap:10px;
      align-items: baseline;
      font-weight: 800;
      letter-spacing: 0.15px;
    }

    .chapterMeta{
      color: var(--muted);
      font-size: 13px;
      white-space: nowrap;
      font-weight: 700;
    }

    .items { padding: 2px 10px 10px 10px; }

    .row{
      display: grid;
      grid-template-columns: 32px 88px 1fr 92px;
      gap: 10px;
      align-items: center;
      padding: 10px 11px;
      border-radius: 12px;
      border: 1px solid transparent;
      user-select: none;
      transition: background 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
    }

    .row:hover{
      border-color: color-mix(in oklab, var(--accent), white 45%);
      background: color-mix(in oklab, var(--accent), white 92%);
      transform: translateX(1px);
    }

    .row.checked{
      background: color-mix(in oklab, var(--good), white 88%);
      border-color: color-mix(in oklab, var(--good), white 42%);
    }

    .row.jumpTarget{
      animation: jumpPulse 0.95s ease;
    }

    .code{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      color: #334269;
      font-weight: 700;
      font-size: 13px;
      font-variant-numeric: tabular-nums;
    }

    .title{
      line-height: 1.35;
      color: #1d2842;
      font-size: 15px;
      font-weight: 700;
    }

    .ts{
      text-align: right;
    }

    .ts a{
      color: color-mix(in oklab, var(--accent), #264f8f 25%);
      text-decoration: none;
      font-variant-numeric: tabular-nums;
      font-weight: 700;
      font-size: 13px;
    }

    .ts a:hover{ text-decoration: underline; }

    .hint{
      margin-top: 10px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }

    .pill{
      display:inline-flex;
      align-items:center;
      gap:8px;
      padding: 7px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.8);
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }

    .dot{
      width: 8px;
      height: 8px;
      border-radius: 999px;
      background: var(--warn);
    }

    .dot.good{ background: var(--good); }
    .dot.bad{ background: var(--bad); }

    .checkToggle{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 7px 11px;
      background: rgba(255,255,255,0.78);
    }

    .checkToggle input{
      accent-color: var(--accent);
      margin: 0;
      width: 15px;
      height: 15px;
    }

    .row input.box{
      width: 17px;
      height: 17px;
      margin: 0;
      accent-color: var(--accent);
      justify-self: center;
    }

    .toast{
      position: fixed;
      right: 18px;
      bottom: 18px;
      max-width: min(300px, calc(100vw - 36px));
      padding: 11px 12px;
      border-radius: 12px;
      color: #172036;
      font-size: 14px;
      font-weight: 800;
      background: linear-gradient(
        135deg,
        color-mix(in oklab, var(--accent), white 78%),
        color-mix(in oklab, var(--accent2), white 82%)
      );
      border: 1px solid color-mix(in oklab, var(--accent), white 42%);
      box-shadow: 0 16px 26px rgba(65, 82, 123, 0.22);
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity 0.2s ease, transform 0.2s ease;
      z-index: 15;
    }

    .toast.show{
      opacity: 1;
      transform: translateY(0);
    }

    @keyframes jumpPulse{
      0%{ transform: scale(1); }
      30%{ transform: scale(1.018); }
      100%{ transform: scale(1); }
    }

    @media (max-width: 760px){
      .wrap { padding: 14px 12px 20px; }
      .toolbar{
        gap: 8px;
      }
      .row{
        grid-template-columns: 28px 64px 1fr 72px;
        gap: 8px;
        padding: 9px 8px;
      }
      .title { font-size: 14px; line-height: 1.3; }
      .code { font-size: 12px; }
      button{ padding: 8px 10px; font-size: 13px; }
      input[type="search"]{ width: min(100%, 82vw); font-size: 13px; }
      select{ font-size: 13px; }
      .checkToggle, .pill { font-size: 12px; }
      .stats { font-size: 13px; }
    }

    @media (prefers-reduced-motion: reduce){
      *{
        animation-duration: 0.001ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.001ms !important;
        scroll-behavior: auto !important;
      }
    }
  </style>
</head>
<body data-theme="ocean">
<div class="wrap">

  <div class="top card">
    <div class="toolbar">
      <div class="left">
        <div>
          <h1>Bash Course Checklist</h1>
          <p class="sub">Click any line to toggle. Your progress saves automatically.</p>
        </div>
      </div>

      <div class="right">
        <label class="checkToggle" for="themePicker" title="Pick a color vibe">
          Theme
          <select id="themePicker" aria-label="Theme picker">
            <option value="ocean">Ocean</option>
            <option value="forest">Forest</option>
            <option value="amber">Amber</option>
          </select>
        </label>
        <span class="pill" title="Overall progress">
          <span class="dot" id="progressDot"></span>
          <span><strong id="progressText">{{ checked_count }}</strong> / {{ total_count }}</span>
          <span>(<span id="progressPct">{{ progress_pct }}</span>%)</span>
        </span>
      </div>
    </div>

    <div class="toolbar compact">
      <div class="left">
        <input id="q" type="search" placeholder="Filter by code or title (e.g. glob, 04-02)" autocomplete="off" />
        <button id="clearFilters">Clear filter</button>
        <label class="checkToggle" for="onlyUnchecked" title="Hide completed lessons">
          <input id="onlyUnchecked" type="checkbox" />
          Only unchecked
        </label>
      </div>
      <div class="right">
        <button class="primary" id="nextUnfinished">Next unfinished</button>
        <button class="primary" id="expandAll">Expand all</button>
        <button class="primary" id="collapseAll">Collapse all</button>
        <button class="good" id="checkVisible">Check visible</button>
        <button class="danger" id="uncheckVisible">Uncheck visible</button>
      </div>
    </div>

    <div class="progressRow">
      <div class="bar" aria-label="Overall progress bar"><div id="progressBar"></div></div>
      <div class="stats" id="progressStats">{{ checked_count }} done</div>
    </div>

    <div class="hint">Tip: use "/" to jump to search, and "Esc" to clear filters quickly.</div>
  </div>

  {% for chapter, items in chapters %}
    <details class="chapter" data-chapter="{{ chapter }}" {% if loop.index0 == 0 %}open{% endif %}>
      <summary>
        <div class="chapterTitle">
          <span>Chapter {{ chapter }}</span>
          <span class="chapterMeta" id="chapterMeta-{{ chapter }}"></span>
        </div>
        <div class="chapterMeta" id="chapterPct-{{ chapter }}"></div>
      </summary>

      <div class="items">
        {% for it in items %}
          <div class="row {% if checked.get(it.code) %}checked{% endif %}"
               data-code="{{ it.code }}"
               data-title="{{ it.title | lower }}"
               role="button"
               tabindex="0"
               aria-label="Toggle {{ it.code }} {{ it.title }}">
            <input
              type="checkbox"
              class="box"
              data-code="{{ it.code }}"
              {% if checked.get(it.code) %}checked{% endif %}
              aria-label="checkbox {{ it.code }}"
            />
            <div class="code">{{ it.code }}</div>
            <div class="title">{{ it.title }}</div>
            <div class="ts"><a href="{{ it.url }}" target="_blank" rel="noreferrer">{{ it.ts }}</a></div>
          </div>
        {% endfor %}
      </div>
    </details>
  {% endfor %}

</div>
<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>
  const THEME_KEY = "bash_course_theme";
  const THEMES = new Set(["ocean", "forest", "amber"]);
  let lastProgressPct = null;
  let toastTimer = null;

  function boxes() {
    return Array.from(document.querySelectorAll('input.box[data-code]'));
  }

  function rows() {
    return Array.from(document.querySelectorAll('.row[data-code]'));
  }

  function chapters() {
    return Array.from(document.querySelectorAll('details.chapter'));
  }

  function currentQuery() {
    const input = document.getElementById('q');
    return input ? input.value : "";
  }

  function visibleRows() {
    return rows().filter(r => r.style.display !== 'none');
  }

  function isOnlyUncheckedEnabled() {
    const toggle = document.getElementById('onlyUnchecked');
    return Boolean(toggle && toggle.checked);
  }

  function setRowChecked(row, checked) {
    row.classList.toggle('checked', checked);
    const box = row.querySelector('input.box');
    if (box) box.checked = checked;
  }

  function showToast(message) {
    const toast = document.getElementById('toast');
    if (!toast) return;

    toast.textContent = message;
    toast.classList.add('show');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      toast.classList.remove('show');
    }, 1900);
  }

  function milestoneFromPct(pct) {
    if (pct >= 100) return 100;
    return Math.floor(pct / 25) * 25;
  }

  function recalcOverallProgress() {
    const all = boxes();
    const done = all.filter(b => b.checked).length;
    const total = all.length;
    const pct = total ? Math.round((done / total) * 100) : 0;

    document.getElementById('progressText').textContent = done.toString();
    document.getElementById('progressPct').textContent = pct.toString();
    document.getElementById('progressStats').textContent = done.toString() + " done, " + (total - done).toString() + " left";
    document.getElementById('progressBar').style.width = pct.toString() + "%";

    const dot = document.getElementById('progressDot');
    dot.classList.remove('good','bad');
    if (pct >= 70) dot.classList.add('good');
    else if (pct <= 20) dot.classList.add('bad');

    if (lastProgressPct !== null && pct > lastProgressPct) {
      const prevMilestone = milestoneFromPct(lastProgressPct);
      const nextMilestone = milestoneFromPct(pct);
      if (nextMilestone > prevMilestone && nextMilestone >= 25) {
        if (nextMilestone === 100) showToast('Course complete. Nice work.');
        else showToast(nextMilestone.toString() + "% complete.");
      }
    }
    lastProgressPct = pct;
  }

  function recalcChapterProgress() {
    for (const ch of chapters()) {
      const chapterId = ch.dataset.chapter;
      const chapterBoxes = Array.from(ch.querySelectorAll('input.box[data-code]'));
      const visible = chapterBoxes.filter(b => b.closest('.row').style.display !== 'none');
      const total = chapterBoxes.length;
      const done = chapterBoxes.filter(b => b.checked).length;

      const meta = document.getElementById('chapterMeta-' + chapterId);
      const pct = document.getElementById('chapterPct-' + chapterId);

      if (meta) meta.textContent = "(" + done + "/" + total + ")";
      const p = total ? Math.round((done / total) * 100) : 0;
      if (pct) pct.textContent = visible.length > 0 ? p + "%" : "hidden";
    }
  }

  async function apiToggle(code, checked) {
    const resp = await fetch('/api/toggle', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, checked })
    });
    if (!resp.ok) throw new Error('toggle failed');
  }

  async function apiBulk(codes, checked) {
    const resp = await fetch('/api/bulk', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ codes, checked })
    });
    if (!resp.ok) throw new Error('bulk failed');
  }

  function applyFilter(q) {
    const needle = q.trim().toLowerCase();
    const onlyUnchecked = isOnlyUncheckedEnabled();

    for (const row of rows()) {
      const code = row.dataset.code.toLowerCase();
      const title = row.dataset.title;
      const box = row.querySelector('input.box');
      const uncheckedOk = !onlyUnchecked || (box && !box.checked);
      const textOk = !needle || code.includes(needle) || title.includes(needle);
      const ok = textOk && uncheckedOk;
      row.style.display = ok ? '' : 'none';
    }

    const filteringActive = Boolean(needle) || onlyUnchecked;

    // Auto-open chapters that still have visible items; close those that don't.
    for (const ch of chapters()) {
      const anyVisible = Array.from(ch.querySelectorAll('.row')).some(r => r.style.display !== 'none');
      if (filteringActive) ch.open = anyVisible;
    }

    recalcChapterProgress();
  }

  function refreshView() {
    applyFilter(currentQuery());
    recalcOverallProgress();
  }

  function loadTheme() {
    const picker = document.getElementById('themePicker');
    let theme = "ocean";
    try {
      const stored = localStorage.getItem(THEME_KEY);
      if (stored && THEMES.has(stored)) theme = stored;
    } catch (_) {}

    document.body.dataset.theme = theme;
    if (picker) picker.value = theme;

    if (picker) {
      picker.addEventListener('change', () => {
        const chosen = THEMES.has(picker.value) ? picker.value : "ocean";
        document.body.dataset.theme = chosen;
        try {
          localStorage.setItem(THEME_KEY, chosen);
        } catch (_) {}
        showToast("Theme changed.");
      });
    }
  }

  function focusNextUnchecked() {
    const target = visibleRows().find((row) => {
      const box = row.querySelector('input.box');
      return box && !box.checked;
    });

    if (!target) {
      showToast("No unfinished visible lessons.");
      return;
    }

    const chapter = target.closest('details.chapter');
    if (chapter) chapter.open = true;

    target.classList.add('jumpTarget');
    window.setTimeout(() => target.classList.remove('jumpTarget'), 950);
    target.scrollIntoView({ behavior: 'smooth', block: 'center' });
    target.focus({ preventScroll: true });
  }

  function toggleRow(row) {
    const box = row.querySelector('input.box');
    const code = row.dataset.code;
    const next = !box.checked;

    setRowChecked(row, next);
    refreshView();

    apiToggle(code, next).catch(() => {
      // revert if save fails
      setRowChecked(row, !next);
      refreshView();
      alert('Failed to save state. Check server logs.');
    });
  }

  // Click anywhere on the row toggles it, except the timestamp link.
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (a) return;

    const row = e.target.closest('.row[data-code]');
    if (!row) return;

    // If user clicked the checkbox itself, let the checkbox handler handle it.
    if (e.target.matches('input.box')) return;

    toggleRow(row);
  });

  // Checkbox changes (keyboard accessible)
  document.addEventListener('change', (e) => {
    const box = e.target;
    if (!box.matches('input.box[data-code]')) return;

    const row = box.closest('.row[data-code]');
    setRowChecked(row, box.checked);
    refreshView();

    apiToggle(box.dataset.code, box.checked).catch(() => {
      setRowChecked(row, !box.checked);
      refreshView();
      alert('Failed to save state. Check server logs.');
    });
  });

  // Keyboard toggle on focused row
  document.addEventListener('keydown', (e) => {
    const activeTag = document.activeElement ? document.activeElement.tagName : "";
    const inTextField = activeTag === "INPUT" || activeTag === "TEXTAREA" || activeTag === "SELECT";
    const q = document.getElementById('q');
    const onlyUnchecked = document.getElementById('onlyUnchecked');

    if (e.key === '/' && !inTextField) {
      e.preventDefault();
      if (q) q.focus();
      return;
    }

    if (e.key === 'Escape') {
      if (q && q.value) {
        q.value = "";
      }
      if (onlyUnchecked && onlyUnchecked.checked) {
        onlyUnchecked.checked = false;
      }
      applyFilter("");
      return;
    }

    const row = document.activeElement && document.activeElement.closest
      ? document.activeElement.closest('.row[data-code]')
      : null;
    if (!row) return;

    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      toggleRow(row);
    }
  });

  document.getElementById('expandAll').addEventListener('click', () => {
    chapters().forEach(ch => ch.open = true);
  });

  document.getElementById('collapseAll').addEventListener('click', () => {
    chapters().forEach(ch => ch.open = false);
  });

  document.getElementById('q').addEventListener('input', (e) => {
    applyFilter(e.target.value);
  });

  document.getElementById('onlyUnchecked').addEventListener('change', () => {
    applyFilter(currentQuery());
  });

  document.getElementById('clearFilters').addEventListener('click', () => {
    const q = document.getElementById('q');
    const onlyUnchecked = document.getElementById('onlyUnchecked');
    if (q) q.value = "";
    if (onlyUnchecked) onlyUnchecked.checked = false;
    applyFilter("");
    showToast("Filters cleared.");
  });

  document.getElementById('nextUnfinished').addEventListener('click', () => {
    focusNextUnchecked();
  });

  document.getElementById('checkVisible').addEventListener('click', async () => {
    const vis = visibleRows();
    if (!vis.length) {
      showToast("No visible lessons to check.");
      return;
    }
    const codes = vis.map(r => r.dataset.code);
    vis.forEach(r => setRowChecked(r, true));
    refreshView();

    try {
      await apiBulk(codes, true);
      showToast("Checked " + codes.length.toString() + " lessons.");
    } catch {
      alert('Failed to bulk save.');
    }
  });

  document.getElementById('uncheckVisible').addEventListener('click', async () => {
    const vis = visibleRows();
    if (!vis.length) {
      showToast("No visible lessons to uncheck.");
      return;
    }
    const codes = vis.map(r => r.dataset.code);
    vis.forEach(r => setRowChecked(r, false));
    refreshView();

    try {
      await apiBulk(codes, false);
      showToast("Unchecked " + codes.length.toString() + " lessons.");
    } catch {
      alert('Failed to bulk save.');
    }
  });

  // Initial setup
  loadTheme();
  applyFilter("");
  recalcOverallProgress();
</script>
</body>
</html>
"""


@app.get("/")
def index():
    init_db()
    checked = get_checked_map()

    total = len(ITEMS)
    checked_count = sum(1 for it in ITEMS if checked.get(it.code, False))
    progress_pct = int(round((checked_count / total) * 100)) if total else 0

    return render_template_string(
        PAGE,
        chapters=group_by_chapter(ITEMS),
        checked=checked,
        total_count=total,
        checked_count=checked_count,
        progress_pct=progress_pct,
    )


@app.post("/api/toggle")
def api_toggle():
    init_db()
    data = request.get_json(silent=True) or {}
    code = str(data.get("code", "")).strip()
    checked = bool(data.get("checked", False))

    valid_codes = {it.code for it in ITEMS}
    if code not in valid_codes:
        return jsonify({"ok": False, "error": "unknown code"}), 400

    set_checked(code, checked)
    return jsonify({"ok": True})


@app.post("/api/bulk")
def api_bulk():
    init_db()
    data = request.get_json(silent=True) or {}
    codes = data.get("codes", [])
    checked = bool(data.get("checked", False))

    if not isinstance(codes, list):
        return jsonify({"ok": False, "error": "codes must be a list"}), 400

    valid = {it.code for it in ITEMS}
    clean_codes = []
    for c in codes:
        c = str(c).strip()
        if c in valid:
            clean_codes.append(c)

    set_many(clean_codes, checked)
    return jsonify({"ok": True, "count": len(clean_codes)})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5010, debug=True)

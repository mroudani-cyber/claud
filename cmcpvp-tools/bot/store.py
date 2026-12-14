"""Tiny SQLite store for tickets, settings, invites and member events. One file: bot/data.db"""
import json
import sqlite3
import time
from pathlib import Path

DB = Path(__file__).resolve().parent / "data.db"
_c = sqlite3.connect(DB, isolation_level=None, check_same_thread=False)
_c.row_factory = sqlite3.Row
_c.executescript("""
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS tickets (
  num INTEGER PRIMARY KEY AUTOINCREMENT, channel_id INTEGER UNIQUE, user_id INTEGER, kind TEXT,
  status TEXT DEFAULT 'open', claimed_by INTEGER, priority TEXT DEFAULT 'normal', subject TEXT,
  created REAL, closed REAL, closed_by INTEGER, close_reason TEXT, last_user REAL, last_staff REAL,
  first_response REAL, warned INTEGER DEFAULT 0, rating INTEGER, feedback TEXT, messages INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS blacklist (user_id INTEGER PRIMARY KEY, reason TEXT, by INTEGER, at REAL);
CREATE TABLE IF NOT EXISTS tags (name TEXT PRIMARY KEY, body TEXT, by INTEGER);
CREATE TABLE IF NOT EXISTS joins (user_id INTEGER, inviter_id INTEGER, code TEXT, at REAL, left REAL, fake INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS events (kind TEXT, user_id INTEGER, at REAL);
""")

DEFAULTS = {
    "welcome_design": 1, "goodbye_design": 1, "welcome_on": True, "goodbye_on": True, "boost_on": True,
    "welcome_dm": True, "welcome_text": "Welcome {mention}! You're our **{count_ord}** member.",
    "goodbye_text": "**{name}** left. We're now **{count}** members.",
    "dm_text": "Welcome to **{server}**, {name}! Read the rules, pick your kits and find a fight. Need help? Open a ticket.",
    "milestone_every": 50, "new_account_days": 7,
    "ticket_max_open": 2, "ticket_cooldown_min": 2, "autoclose_hours": 48, "delete_after_min": 0, "ping_staff": True,
    "support_hours": "", "transcript_dm": True,
}


def get(key):
    r = _c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return json.loads(r["value"]) if r else DEFAULTS.get(key)


def put(key, value):
    _c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, json.dumps(value)))


def q(sql, *args):
    return _c.execute(sql, args).fetchall()


def one(sql, *args):
    return _c.execute(sql, args).fetchone()


def run(sql, *args):
    cur = _c.execute(sql, args)
    return cur.lastrowid


def now():
    return time.time()

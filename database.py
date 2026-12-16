
"""MLingo persistence layer: accounts, lesson progress, XP, streaks and challenges."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_PATH = Path(
    os.getenv(
        "MLINGO_DB_PATH",
        Path(__file__).parent / "data" / "mlingo_users.db"
    )
)

PBKDF2_ITERATIONS = 600_000


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")

    return conn


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def init_db():
    with _connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS lesson_progress (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            lesson_id INTEGER NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            best_score INTEGER NOT NULL DEFAULT 0,
            attempts INTEGER NOT NULL DEFAULT 0,
            completed_at TEXT,
            PRIMARY KEY (user_id, lesson_id)
        );

        CREATE TABLE IF NOT EXISTS xp_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            event_key TEXT NOT NULL,
            amount INTEGER NOT NULL,
            reason TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, event_key)
        );

        CREATE TABLE IF NOT EXISTS activity_days (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            activity_date TEXT NOT NULL,
            PRIMARY KEY(user_id, activity_date)
        );

        CREATE TABLE IF NOT EXISTS daily_challenges (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            challenge_date TEXT NOT NULL,
            challenge_id TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            claimed_at TEXT,
            PRIMARY KEY(user_id, challenge_date)
        );

        CREATE INDEX IF NOT EXISTS idx_xp_user
        ON xp_ledger(user_id);

        CREATE INDEX IF NOT EXISTS idx_users_xp
        ON users(id);
        """)


# --------------------------------------------------
# PASSWORD SECURITY
# --------------------------------------------------

def _hash_password(password: str, salt_hex: Optional[str] = None):

    salt = (
        bytes.fromhex(salt_hex)
        if salt_hex
        else secrets.token_bytes(16)
    )

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS
    )

    return digest.hex(), salt.hex()


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

def create_user(email: str, display_name: str, password: str):

    email = email.strip().lower()
    display_name = display_name.strip()

    if len(password) < 10:
        return False, "Use a password with at least 10 characters."

    if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."

    if not display_name:
        return False, "Enter a display name."

    pw_hash, salt = _hash_password(password)

    try:
        with _connect() as c:

            cur = c.execute(
                """
                INSERT INTO users
                (email, display_name, password_hash, password_salt, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    email,
                    display_name[:40],
                    pw_hash,
                    salt,
                    datetime.utcnow().isoformat(timespec="seconds")
                )
            )

            user_id = cur.lastrowid

        return True, {
            "id": user_id,
            "email": email,
            "display_name": display_name[:40]
        }

    except sqlite3.IntegrityError:
        return False, (
            "An account with those details could not be created. "
            "Try logging in or use another email."
        )


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

def authenticate(email: str, password: str):

    with _connect() as c:
        row = c.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),)
        ).fetchone()

    if row is None:
        _hash_password(
            password,
            "00112233445566778899aabbccddeeff"
        )
        return None

    candidate, _ = _hash_password(
        password,
        row["password_salt"]
    )

    if not hmac.compare_digest(
        candidate,
        row["password_hash"]
    ):
        return None

    return {
        "id": row["id"],
        "email": row["email"],
        "display_name": row["display_name"]
    }


# --------------------------------------------------
# GET USER DETAILS
# --------------------------------------------------

def get_user(user_id: int):

    with _connect() as c:
        row = c.execute(
            """
            SELECT id, email, display_name, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    return dict(row) if row else None


# --------------------------------------------------
# GET STUDENT PROGRESS AND XP
# --------------------------------------------------

def get_progress(user_id: int):

    with _connect() as c:

        rows = c.execute(
            """
            SELECT lesson_id, completed, best_score,
                   attempts, completed_at
            FROM lesson_progress
            WHERE user_id = ?
            ORDER BY lesson_id
            """,
            (user_id,)
        ).fetchall()

        xp = c.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM xp_ledger
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()[0]

    progress = {
        int(row["lesson_id"]): dict(row)
        for row in rows
    }

    return progress, int(xp)


# --------------------------------------------------
# RECORD LESSON COMPLETION
# --------------------------------------------------

def record_lesson_completion(
    user_id: int,
    lesson_id: int,
    score: int,
    total: int = 5,
    xp_award: int = 50,
    today: Optional[date] = None
):
    """
    Save lesson completion and best score.
    Award first-completion XP only once.
    """

    if total <= 0:
        raise ValueError("Total quiz questions must be positive.")

    if xp_award < 0:
        raise ValueError("XP award cannot be negative.")

    today = today or date.today()

    score = max(0, min(int(score), int(total)))

    now = datetime.utcnow().isoformat(timespec="seconds")

    with _connect() as c:

        c.execute(
            """
            INSERT INTO lesson_progress
            (user_id, lesson_id, completed, best_score,
             attempts, completed_at)
            VALUES (?, ?, 1, ?, 1, ?)

            ON CONFLICT(user_id, lesson_id)
            DO UPDATE SET
                completed = 1,
                best_score = MAX(best_score, excluded.best_score),
                attempts = attempts + 1,
                completed_at = COALESCE(
                    completed_at,
                    excluded.completed_at
                )
            """,
            (user_id, lesson_id, score, now)
        )

        c.execute(
            """
            INSERT OR IGNORE INTO xp_ledger
            (user_id, event_key, amount, reason, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                f"lesson:{lesson_id}:first-completion",
                xp_award,
                f"Completed lesson {lesson_id}",
                now
            )
        )

        c.execute(
            """
            INSERT OR IGNORE INTO activity_days
            (user_id, activity_date)
            VALUES (?, ?)
            """,
            (user_id, today.isoformat())
        )


# --------------------------------------------------
# AWARD XP
# --------------------------------------------------

def award_xp(
    user_id: int,
    event_key: str,
    amount: int,
    reason: str,
    today: Optional[date] = None
):

    if amount <= 0:
        raise ValueError("XP amount must be positive.")

    if not event_key.strip():
        raise ValueError("XP event key cannot be empty.")

    now = datetime.utcnow().isoformat(timespec="seconds")
    today = today or date.today()

    with _connect() as c:

        cur = c.execute(
            """
            INSERT OR IGNORE INTO xp_ledger
            (user_id, event_key, amount, reason, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, event_key, amount, reason, now)
        )

        if cur.rowcount:

            c.execute(
                """
                INSERT OR IGNORE INTO activity_days
                (user_id, activity_date)
                VALUES (?, ?)
                """,
                (user_id, today.isoformat())
            )

            return True

    return False


# --------------------------------------------------
# MARK DAILY ACTIVITY
# --------------------------------------------------

def mark_activity(
    user_id: int,
    today: Optional[date] = None
):

    today = today or date.today()

    with _connect() as c:

        c.execute(
            """
            INSERT OR IGNORE INTO activity_days
            (user_id, activity_date)
            VALUES (?, ?)
            """,
            (user_id, today.isoformat())
        )


# --------------------------------------------------
# STREAK CALCULATION
# --------------------------------------------------

def get_streak(
    user_id: int,
    today: Optional[date] = None
):

    today = today or date.today()

    with _connect() as c:

        rows = c.execute(
            """
            SELECT activity_date
            FROM activity_days
            WHERE user_id = ?
            ORDER BY activity_date DESC
            """,
            (user_id,)
        ).fetchall()

    days = {
        date.fromisoformat(row["activity_date"])
        for row in rows
    }

    if not days:
        return 0, 0

    anchor = (
        today
        if today in days
        else today - timedelta(days=1)
    )

    current = 0

    while anchor - timedelta(days=current) in days:
        current += 1

    best = 0
    run = 0
    prev = None

    for d in sorted(days):

        if prev is None or d == prev + timedelta(days=1):
            run += 1
        else:
            run = 1

        best = max(best, run)
        prev = d

    return current, best


# --------------------------------------------------
# DAILY CHALLENGE
# --------------------------------------------------

def get_daily_challenge(
    user_id: int,
    today: Optional[date] = None
):

    today = today or date.today()

    challenges = [
        (
            "read_lesson",
            "Read any lesson",
            "Open and study one lesson",
            10
        ),
        (
            "perfect_quiz",
            "Aim for a perfect quiz",
            "Score 5/5 in any lesson quiz",
            25
        ),
        (
            "finish_lesson",
            "Complete a lesson",
            "Finish one lesson quiz",
            20
        )
    ]

    index = (today.toordinal() + user_id) % len(challenges)

    cid, title, description, reward = challenges[index]

    with _connect() as c:

        c.execute(
            """
            INSERT OR IGNORE INTO daily_challenges
            (user_id, challenge_date, challenge_id)
            VALUES (?, ?, ?)
            """,
            (user_id, today.isoformat(), cid)
        )

        row = c.execute(
            """
            SELECT completed
            FROM daily_challenges
            WHERE user_id = ? AND challenge_date = ?
            """,
            (user_id, today.isoformat())
        ).fetchone()

    return {
        "id": cid,
        "title": title,
        "description": description,
        "reward": reward,
        "completed": bool(row[0])
    }


# --------------------------------------------------
# COMPLETE DAILY CHALLENGE
# --------------------------------------------------

def complete_daily_challenge(
    user_id: int,
    today: Optional[date] = None
):

    today = today or date.today()

    challenge = get_daily_challenge(user_id, today)

    now = datetime.utcnow().isoformat(timespec="seconds")

    with _connect() as c:

        cur = c.execute(
            """
            UPDATE daily_challenges
            SET completed = 1, claimed_at = ?
            WHERE user_id = ?
              AND challenge_date = ?
              AND completed = 0
            """,
            (now, user_id, today.isoformat())
        )

    if cur.rowcount:

        award_xp(
            user_id,
            f"daily:{today.isoformat()}:{challenge['id']}",
            challenge["reward"],
            "Daily challenge bonus",
            today
        )

        return True, challenge["reward"]

    return False, 0


# --------------------------------------------------
# LEADERBOARD
# FIXED: XP OVERCOUNTING
# --------------------------------------------------

def get_leaderboard(limit: int = 20):

    with _connect() as c:

        rows = c.execute(
            """
            SELECT
                u.display_name,

                COALESCE(
                    (
                        SELECT SUM(x.amount)
                        FROM xp_ledger x
                        WHERE x.user_id = u.id
                    ),
                    0
                ) AS xp,

                COALESCE(
                    (
                        SELECT COUNT(*)
                        FROM lesson_progress p
                        WHERE p.user_id = u.id
                          AND p.completed = 1
                    ),
                    0
                ) AS lessons

            FROM users u

            ORDER BY
                xp DESC,
                lessons DESC,
                u.display_name COLLATE NOCASE

            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [dict(row) for row in rows]


# --------------------------------------------------
# BADGE SYSTEM
# --------------------------------------------------

def get_badge(xp: int):

    if xp >= 1000:
        return "🏆 Champion"

    if xp >= 500:
        return "🥇 Gold Owl"

    if xp >= 200:
        return "🥈 Silver Owl"

    if xp >= 50:
        return "🥉 Bronze Owl"

    return "🌱 Beginner"

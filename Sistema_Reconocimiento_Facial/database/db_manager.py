import sqlite3
import random
import datetime
import hashlib
import os
from config import DB_PATH


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
        PRAGMA journal_mode=WAL;

        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT UNIQUE NOT NULL,
            full_name   TEXT NOT NULL,
            email       TEXT,
            program     TEXT,
            semester    INTEGER,
            photo_path  TEXT,
            face_encoding BLOB,
            enrolled_at TEXT DEFAULT (datetime('now')),
            is_active   INTEGER DEFAULT 1,
            last_seen   TEXT
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT NOT NULL,
            date        TEXT NOT NULL,
            time_in     TEXT,
            time_out    TEXT,
            status      TEXT DEFAULT 'present',
            confidence  REAL DEFAULT 0.0,
            camera_id   INTEGER DEFAULT 1,
            verified    INTEGER DEFAULT 1,
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS recognition_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT DEFAULT (datetime('now')),
            student_id  TEXT,
            confidence  REAL,
            status      TEXT,
            camera_id   INTEGER,
            processing_ms INTEGER
        );

        CREATE TABLE IF NOT EXISTS cameras (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT,
            location    TEXT,
            status      TEXT DEFAULT 'online',
            last_ping   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            type        TEXT,
            title       TEXT,
            message     TEXT,
            severity    TEXT DEFAULT 'info',
            created_at  TEXT DEFAULT (datetime('now')),
            is_read     INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT UNIQUE,
            full_name   TEXT,
            role        TEXT DEFAULT 'admin',
            email       TEXT,
            password    TEXT,
            created_at  TEXT DEFAULT (datetime('now'))
        );
    """)

    conn.commit()

    if _row_count(c, "students") == 0:
        _seed_demo_data(conn, c)

    conn.close()


def _row_count(c, table):
    c.execute(f"SELECT COUNT(*) FROM {table}")
    return c.fetchone()[0]


def _seed_demo_data(conn, c):
    programs = [
        ("Computer Science", "CS"),
        ("Software Engineering", "SE"),
        ("Data Science", "DS"),
        ("Cybersecurity", "CYB"),
        ("Electrical Engineering", "EE"),
        ("Business Informatics", "BI"),
    ]

    first_names = [
        "Alejandro","Sofia","Carlos","Valentina","Miguel","Isabella",
        "Diego","Camila","Andres","Maria","Luis","Ana","Jorge","Laura",
        "Pablo","Daniela","Ricardo","Natalia","Sergio","Paola",
        "Fernando","Carolina","Oscar","Gabriela","Rafael","Monica",
        "David","Patricia","Juan","Elizabeth","Roberto","Sandra",
        "Victor","Angela","Eduardo","Claudia","Hector","Marcela",
        "Raul","Veronica","Gustavo","Alejandra","Antonio","Beatriz",
        "Manuel","Diana","Ernesto","Rosa","Alfredo","Elena",
    ]

    last_names = [
        "Garcia","Rodriguez","Martinez","Lopez","Hernandez","Gonzalez",
        "Perez","Sanchez","Ramirez","Torres","Flores","Rivera",
        "Gomez","Diaz","Reyes","Morales","Cruz","Ortiz",
        "Gutierrez","Chavez","Ramos","Mendoza","Ruiz","Alvarez",
        "Castillo","Jimenez","Moreno","Romero","Herrera","Medina",
    ]

    students = []
    for i in range(1, 48):
        fn = random.choice(first_names)
        ln1 = random.choice(last_names)
        ln2 = random.choice(last_names)
        prog, code = random.choice(programs)
        sem = random.randint(1, 10)
        sid = f"{code}{2020 + random.randint(0, 4)}{str(i).zfill(4)}"
        email = f"{fn.lower()}.{ln1.lower()}@universidad.edu"
        students.append((sid, f"{fn} {ln1} {ln2}", email, prog, sem))

    c.executemany(
        "INSERT OR IGNORE INTO students (student_id,full_name,email,program,semester) VALUES (?,?,?,?,?)",
        students,
    )

    today = datetime.date.today()
    att_rows = []
    for day_offset in range(30):
        day = today - datetime.timedelta(days=day_offset)
        if day.weekday() >= 5:
            continue
        for sid, name, *_ in students:
            present = random.random() < 0.90
            if present:
                h = random.randint(7, 8)
                m = random.randint(0, 59)
                s_val = random.randint(0, 59)
                confidence = round(random.uniform(92.0, 99.9), 2)
                att_rows.append((
                    sid, str(day),
                    f"{h:02d}:{m:02d}:{s_val:02d}",
                    f"{h+8:02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
                    "present", confidence, random.randint(1, 12)
                ))

    c.executemany(
        "INSERT INTO attendance (student_id,date,time_in,time_out,status,confidence,camera_id) VALUES (?,?,?,?,?,?,?)",
        att_rows,
    )

    log_rows = []
    for _ in range(500):
        dt = datetime.datetime.now() - datetime.timedelta(
            hours=random.randint(0, 72),
            minutes=random.randint(0, 59)
        )
        sid, *_ = random.choice(students)
        log_rows.append((
            dt.strftime("%Y-%m-%d %H:%M:%S"),
            sid,
            round(random.uniform(88, 99.9), 2),
            "verified",
            random.randint(1, 12),
            random.randint(180, 520),
        ))
    c.executemany(
        "INSERT INTO recognition_log (timestamp,student_id,confidence,status,camera_id,processing_ms) VALUES (?,?,?,?,?,?)",
        log_rows,
    )

    cameras_data = [
        ("CAM-01", "Main Entrance",     "online"),
        ("CAM-02", "Library A",         "online"),
        ("CAM-03", "Lab 101",           "online"),
        ("CAM-04", "Cafeteria",         "online"),
        ("CAM-05", "Admin Building",    "online"),
        ("CAM-06", "Auditorium",        "online"),
        ("CAM-07", "Parking Lot A",     "online"),
        ("CAM-08", "Sports Complex",    "online"),
        ("CAM-09", "Dormitory A",       "offline"),
        ("CAM-10", "Lab 202",           "online"),
        ("CAM-11", "Gymnasium",         "online"),
        ("CAM-12", "Conference Room",   "online"),
    ]
    c.executemany("INSERT INTO cameras (name,location,status) VALUES (?,?,?)", cameras_data)

    alerts_data = [
        ("warning", "Low Attendance Alert", "CS2022 group attendance dropped below 80% threshold.", "warning"),
        ("info",    "System Update Ready",  "AttendPro v2.5.0 is available for upgrade.", "info"),
        ("critical","Camera Offline",       "CAM-09 (Dormitory A) is not responding.", "error"),
    ]
    c.executemany(
        "INSERT INTO alerts (type,title,message,severity) VALUES (?,?,?,?)",
        alerts_data,
    )

    pw_hash = hashlib.sha256("admin123".encode()).hexdigest()
    c.execute(
        "INSERT OR IGNORE INTO users (username,full_name,role,email,password) VALUES (?,?,?,?,?)",
        ("admin", "Dr. Ana Martínez", "Administrator", "admin@universidad.edu", pw_hash),
    )

    conn.commit()


# ── Query helpers ────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_conn()
    c = conn.cursor()
    today = str(datetime.date.today())

    c.execute("SELECT COUNT(*) FROM students WHERE is_active=1")
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=? AND status='present'", (today,))
    present = c.fetchone()[0]

    c.execute("SELECT AVG(confidence) FROM recognition_log WHERE date(timestamp)=?", (today,))
    avg_conf = c.fetchone()[0] or 97.3

    c.execute("SELECT COUNT(*) FROM recognition_log WHERE date(timestamp)=?", (today,))
    recogs = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM cameras WHERE status='online'")
    cams = c.fetchone()[0]

    conn.close()
    return {
        "total_students":   total,
        "present_today":    present,
        "absent_today":     max(0, total - present),
        "accuracy":         round(avg_conf, 1),
        "recognitions":     recogs,
        "active_cameras":   cams,
        "attendance_rate":  round((present / total * 100) if total else 0, 1),
    }


def get_weekly_attendance():
    conn = get_conn()
    c = conn.cursor()
    today = datetime.date.today()
    data = []
    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        c.execute(
            "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=? AND status='present'",
            (str(d),),
        )
        cnt = c.fetchone()[0]
        data.append({"day": d.strftime("%a"), "count": cnt, "date": str(d)})
    conn.close()
    return data


def get_recent_recognitions(limit=20):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT rl.timestamp, rl.student_id, s.full_name, rl.confidence,
               rl.status, rl.camera_id, rl.processing_ms
        FROM recognition_log rl
        LEFT JOIN students s ON rl.student_id = s.student_id
        ORDER BY rl.timestamp DESC LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_attendance_records(date_filter=None, limit=100):
    conn = get_conn()
    c = conn.cursor()
    if date_filter:
        c.execute("""
            SELECT a.*, s.full_name, s.program, s.semester
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.date = ?
            ORDER BY a.time_in DESC LIMIT ?
        """, (date_filter, limit))
    else:
        c.execute("""
            SELECT a.*, s.full_name, s.program, s.semester
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            ORDER BY a.date DESC, a.time_in DESC LIMIT ?
        """, (limit,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_students(search=None):
    conn = get_conn()
    c = conn.cursor()
    if search:
        q = f"%{search}%"
        c.execute(
            "SELECT * FROM students WHERE full_name LIKE ? OR student_id LIKE ? OR program LIKE ?",
            (q, q, q),
        )
    else:
        c.execute("SELECT * FROM students ORDER BY full_name")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def register_student(student_id, full_name, email, program, semester, photo_path=None):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO students (student_id,full_name,email,program,semester,photo_path) VALUES (?,?,?,?,?,?)",
        (student_id, full_name, email, program, semester, photo_path),
    )
    conn.commit()
    conn.close()


def log_recognition(student_id, confidence, status, camera_id, processing_ms):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO recognition_log (student_id,confidence,status,camera_id,processing_ms) VALUES (?,?,?,?,?)",
        (student_id, confidence, status, camera_id, processing_ms),
    )
    conn.commit()
    conn.close()


def mark_attendance(student_id, confidence, camera_id=1):
    conn = get_conn()
    c = conn.cursor()
    today = str(datetime.date.today())
    now = datetime.datetime.now().strftime("%H:%M:%S")
    c.execute(
        "SELECT id FROM attendance WHERE student_id=? AND date=?",
        (student_id, today),
    )
    if not c.fetchone():
        c.execute(
            "INSERT INTO attendance (student_id,date,time_in,status,confidence,camera_id) VALUES (?,?,?,?,?,?)",
            (student_id, today, now, "present", confidence, camera_id),
        )
        conn.commit()
    conn.close()


def get_program_stats():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT program, COUNT(*) as total,
               ROUND(AVG(a.confidence),1) as avg_conf
        FROM students s
        LEFT JOIN attendance a ON s.student_id = a.student_id
        WHERE s.is_active=1
        GROUP BY program ORDER BY total DESC
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_alerts(unread_only=False):
    conn = get_conn()
    c = conn.cursor()
    if unread_only:
        c.execute("SELECT * FROM alerts WHERE is_read=0 ORDER BY created_at DESC")
    else:
        c.execute("SELECT * FROM alerts ORDER BY created_at DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def mark_alert_read(alert_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE alerts SET is_read=1 WHERE id=?", (alert_id,))
    conn.commit()
    conn.close()

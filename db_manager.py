import sqlite3
import os
import pandas as pd
from datetime import datetime

DB_DIR = "database"
DB_PATH = os.path.join(DB_DIR, "student_performance.db")

def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Predictions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        student_name TEXT,
        usn TEXT,
        g1 REAL NOT NULL,
        g2 REAL NOT NULL,
        study_hours REAL NOT NULL,
        studytime INTEGER NOT NULL,
        absences INTEGER NOT NULL,
        failures INTEGER NOT NULL,
        predicted_grade REAL NOT NULL,
        model_name TEXT NOT NULL
    )
    """)

    # 2. Quiz Results Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quiz_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        student_name TEXT,
        usn TEXT,
        topic_studied TEXT NOT NULL,
        time_spent_hours REAL NOT NULL,
        score INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        percentage REAL NOT NULL,
        weak_topics TEXT,
        understanding_level TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

def save_prediction(student_name, usn, g1, g2, study_hours, studytime, absences, failures, predicted_grade, model_name):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO predictions (
        timestamp, student_name, usn, g1, g2, study_hours, studytime, absences, failures, predicted_grade, model_name
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (now_str, student_name, usn, g1, g2, study_hours, studytime, absences, failures, predicted_grade, model_name))

    conn.commit()
    rec_id = cursor.lastrowid
    conn.close()
    return rec_id

def get_all_predictions():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT * FROM predictions ORDER BY id ASC", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df

def save_quiz_result(student_name, usn, topic_studied, time_spent_hours, score, total_questions, percentage, weak_topics_list, understanding_level):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    weak_topics_str = ", ".join(weak_topics_list) if weak_topics_list else "None"

    cursor.execute("""
    INSERT INTO quiz_results (
        timestamp, student_name, usn, topic_studied, time_spent_hours, score, total_questions, percentage, weak_topics, understanding_level
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (now_str, student_name, usn, topic_studied, time_spent_hours, score, total_questions, percentage, weak_topics_str, understanding_level))

    conn.commit()
    rec_id = cursor.lastrowid
    conn.close()
    return rec_id

def get_all_quiz_results():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT * FROM quiz_results ORDER BY id ASC", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df

def clear_all_history():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM predictions")
    cursor.execute("DELETE FROM quiz_results")
    conn.commit()
    conn.close()

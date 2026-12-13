
"""
Vocabulary Quest
SQLite database management.

Author: Gislaine Pires
Date: December 2026
"""

import sqlite3
import os


# Keep the database in the project folder
DATABASE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "vocabulary.db"
)


def create_database():
    """Create the database and its tables."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vocabulary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER,
            word TEXT NOT NULL,
            english_translation TEXT,
            example_sentence TEXT,
            sentence_translation TEXT,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id)
        )
    """)

    connection.commit()
    connection.close()


def save_lesson(language, topic, vocabulary):
    """Save a lesson and its vocabulary."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO lessons (language, topic)
        VALUES (?, ?)
    """, (language, topic))

    lesson_id = cursor.lastrowid

    for item in vocabulary:
        cursor.execute("""
            INSERT INTO vocabulary (
                lesson_id,
                word,
                english_translation,
                example_sentence,
                sentence_translation
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            lesson_id,
            item["word"],
            item["english_translation"],
            item["example_sentence"],
            item["sentence_translation"]
        ))

    connection.commit()
    connection.close()

    return lesson_id


def update_score(lesson_id, score):
    """Save the quiz score for a lesson."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE lessons
        SET score = ?
        WHERE id = ?
    """, (score, lesson_id))

    connection.commit()
    connection.close()


def get_history():
    """Retrieve all saved lessons and their quiz scores."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, language, topic, score, created_at
        FROM lessons
        ORDER BY id DESC
    """)

    history = cursor.fetchall()
    connection.close()

    return history

def get_lesson_vocabulary(lesson_id):
    """Retrieve vocabulary words from a saved lesson."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT word, english_translation,
               example_sentence, sentence_translation
        FROM vocabulary
        WHERE lesson_id = ?
    """, (lesson_id,))

    vocabulary = cursor.fetchall()
    connection.close()

    return vocabulary


if __name__ == "__main__":
    create_database()
    print("Database created successfully!")

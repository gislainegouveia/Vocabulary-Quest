
"""
Vocabulary Quest
A language learning application using Python, Tkinter and Gemini API.

Author: Your Name
Date: December 2026
"""

import tkinter as tk
from tkinter import messagebox
import os
import json
from database import create_database, save_lesson, update_score, get_history, get_lesson_vocabulary

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load the API key
folder = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(folder, ".env")
load_dotenv(dotenv_path=env_path, override=True)

API_KEY = os.getenv("GEMINI_API_KEY")


class VocabularyQuest:

    def __init__(self):
        """Create the main application window."""

        self.window = tk.Tk()
        self.window.title("Vocabulary Quest")
        self.window.geometry("750x700")
        self.window.resizable(False, False)

        self.vocabulary = []
        self.questions = []
        self.current_question = 0
        self.score = 0
        self.lesson_id = None

        # Create the database when the application starts
        create_database()

        tk.Label(
            self.window,
            text="Vocabulary Quest",
            font=("Arial", 22, "bold")
        ).pack(pady=15)

        tk.Label(
            self.window,
            text="Learn new words and improve your vocabulary!",
            font=("Arial", 11)
        ).pack(pady=5)

        tk.Label(
            self.window,
            text="Enter the language you want to learn:"
        ).pack(pady=(15, 5))

        self.language_entry = tk.Entry(
            self.window, width=35
        )
        self.language_entry.pack()

        tk.Label(
            self.window,
            text="Enter a topic (food, travel, school, etc.):"
        ).pack(pady=(15, 5))

        self.topic_entry = tk.Entry(
            self.window, width=35
        )
        self.topic_entry.pack()

        self.generate_button = tk.Button(
            self.window,
            text="GENERATE VOCABULARY",
            width=25,
            command=self.handle_click
        )
        self.generate_button.pack(pady=12)

        self.status_label = tk.Label(
            self.window,
            text="Choose a language and topic to begin."
        )
        self.status_label.pack(pady=5)

        self.output = tk.Text(
            self.window,
            width=85,
            height=16,
            wrap=tk.WORD
        )
        self.output.pack(pady=10)

        self.quiz_button = tk.Button(
            self.window,
            text="START QUIZ",
            width=25,
            state=tk.DISABLED,
            command=self.start_quiz
        )
        self.quiz_button.pack(pady=5)
        self.history_button = tk.Button(
            self.window,
            text="VIEW HISTORY",
            width=25,
            command=self.show_history
    )
        self.history_button.pack(pady=5)
    
        

        # Quiz area
        self.quiz_frame = tk.Frame(self.window)

        self.question_label = tk.Label(
            self.quiz_frame,
            text="",
            font=("Arial", 12, "bold"),
            wraplength=650
        )
        self.question_label.pack(pady=10)

        self.answer_var = tk.StringVar()

        self.options_frame = tk.Frame(self.quiz_frame)
        self.options_frame.pack(pady=5)

        self.feedback_label = tk.Label(
            self.quiz_frame,
            text="",
            font=("Arial", 10)
        )
        self.feedback_label.pack(pady=5)

        self.submit_button = tk.Button(
            self.quiz_frame,
            text="SUBMIT ANSWER",
            width=20,
            command=self.submit_answer
        )
        self.submit_button.pack(pady=5)

        self.window.mainloop()

    def generate_vocabulary(self, language, topic):
        """Ask Gemini to generate 10 vocabulary words."""

        client = genai.Client(api_key=API_KEY)

        prompt = f"""
        You are a language teacher.

        Generate exactly 10 vocabulary words.

        Language: {language}
        Topic: {topic}

        For each word provide:
        - word
        - english_translation
        - example_sentence
        - sentence_translation

        Return only JSON in this format:

        {{
            "vocabulary": [
                {{
                    "word": "example",
                    "english_translation": "translation",
                    "example_sentence": "sentence",
                    "sentence_translation": "English sentence"
                }}
            ]
        }}
        """

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        data = json.loads(response.text)
        vocabulary = data["vocabulary"]

        if len(vocabulary) != 10:
            raise ValueError("Gemini did not return 10 words.")

        return vocabulary

    def generate_quiz(self):
        """Ask Gemini to create 5 multiple-choice questions."""

        client = genai.Client(api_key=API_KEY)

        vocabulary_text = json.dumps(
            self.vocabulary,
            ensure_ascii=False
        )

        prompt = f"""
        You are a language teacher.

        Create exactly 5 multiple-choice questions
        using ONLY the vocabulary below.

        Vocabulary:
        {vocabulary_text}

        Each question must have:
        - question: the question in English
        - options: exactly 4 possible answers
        - correct_answer: the exact correct option

        Return only valid JSON in this format:

        {{
            "questions": [
                {{
                    "question": "What is the Spanish word for house?",
                    "options": [
                        "Casa",
                        "Perro",
                        "Agua",
                        "Libro"
                    ],
                    "correct_answer": "Casa"
                }}
            ]
        }}
        """

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        data = json.loads(response.text)
        questions = data["questions"]

        if len(questions) != 5:
            raise ValueError("Gemini did not return 5 questions.")

        for question in questions:
            if len(question["options"]) != 4:
                raise ValueError("A question does not have 4 options.")

            if question["correct_answer"] not in question["options"]:
                raise ValueError("Correct answer is not in the options.")

        return questions

    def handle_click(self):
        """Get user input and display vocabulary."""

        language = self.language_entry.get().strip()
        topic = self.topic_entry.get().strip()

        if not language or not topic:
            messagebox.showwarning(
                "Missing Information",
                "Please enter both language and topic."
            )
            return

        if not API_KEY:
            messagebox.showerror(
                "API Key Error",
                "Please check your GEMINI_API_KEY in the .env file."
            )
            return

        self.generate_button.config(state=tk.DISABLED)
        self.quiz_button.config(state=tk.DISABLED)
        self.status_label.config(text="Generating vocabulary...")
        self.window.update_idletasks()

        try:
            self.vocabulary = self.generate_vocabulary(
                language, topic
            )
            # Save vocabulary in the database
            self.lesson_id = save_lesson(
                language,
                topic,
                self.vocabulary
            )

            self.output.delete("1.0", tk.END)
            self.quiz_frame.pack_forget()

            self.output.insert(
                tk.END,
                f"Your {language} vocabulary - Topic: {topic}\n"
            )
            self.output.insert(tk.END, "=" * 55 + "\n\n")

            for number, item in enumerate(
                self.vocabulary, start=1
            ):
                self.output.insert(
                    tk.END, f"{number}. {item['word']}\n"
                )
                self.output.insert(
                    tk.END,
                    f"English: {item['english_translation']}\n"
                )
                self.output.insert(
                    tk.END,
                    f"Example: {item['example_sentence']}\n"
                )
                self.output.insert(
                    tk.END,
                    f"Translation: {item['sentence_translation']}\n\n"
                )

            self.status_label.config(
                text="Vocabulary generated successfully!"
            )
            self.quiz_button.config(state=tk.NORMAL)

        except Exception as error:
            messagebox.showerror(
                "Error", f"Something went wrong:\n{error}"
            )
            self.status_label.config(
                text="Could not generate vocabulary."
            )

        finally:
            self.generate_button.config(state=tk.NORMAL)

    def start_quiz(self):
        """Generate quiz questions and show the first question."""

        self.quiz_button.config(state=tk.DISABLED)
        self.status_label.config(text="Generating quiz...")
        self.window.update_idletasks()

        try:
            self.questions = self.generate_quiz()
            self.current_question = 0
            self.score = 0

            self.output.pack_forget()
            self.quiz_button.pack_forget()

            self.quiz_frame.pack(pady=15)

            self.show_question()

        except Exception as error:
            messagebox.showerror(
                "Quiz Error", f"Could not generate quiz:\n{error}"
            )
            self.quiz_button.config(state=tk.NORMAL)
            self.status_label.config(
                text="Could not generate quiz."
            )

    def show_question(self):
        """Display the current quiz question and its options."""

        question = self.questions[self.current_question]

        self.question_label.config(
            text=(
                f"Question {self.current_question + 1} of 5\n\n"
                f"{question['question']}"
            )
        )

        self.answer_var.set("")

        for widget in self.options_frame.winfo_children():
            widget.destroy()

        for option in question["options"]:
            tk.Radiobutton(
                self.options_frame,
                text=option,
                variable=self.answer_var,
                value=option,
                font=("Arial", 11)
            ).pack(anchor="w", pady=3)

        self.feedback_label.config(text="")

        self.submit_button.config(
            text="SUBMIT ANSWER",
            state=tk.NORMAL,
            command=self.submit_answer
        )

        self.status_label.config(
            text=f"Current score: {self.score}"
        )

    def submit_answer(self):
        """Check the answer and update the score."""

        selected_answer = self.answer_var.get()

        if not selected_answer:
            messagebox.showwarning(
                "No Answer",
                "Please select an answer."
            )
            return

        question = self.questions[self.current_question]
        correct_answer = question["correct_answer"]

        if selected_answer == correct_answer:
            self.score += 1
            self.feedback_label.config(
                text=f"Correct! Answer: {correct_answer}",
                fg="green"
            )
        else:
            self.feedback_label.config(
                text=f"Incorrect! Correct answer: {correct_answer}",
                fg="red"
            )

        self.status_label.config(
            text=f"Current score: {self.score}"
        )

        self.submit_button.config(
            text="NEXT QUESTION",
            command=self.next_question
        )

    def next_question(self):
        """Move to the next question or finish the quiz."""

        self.current_question += 1

        if self.current_question < len(self.questions):
            self.show_question()
        else:
            self.finish_quiz()

    def finish_quiz(self):
        """Display the final quiz score."""

        # Save the final quiz score
        if self.lesson_id is not None:
            update_score(self.lesson_id, self.score)

        self.question_label.config(
            text="Quiz Completed!"
        )
        self.options_frame.pack_forget()
        self.feedback_label.config(
            text=f"You scored {self.score} out of 5!",
            fg="blue"
        )

        self.submit_button.config(
            text="BACK TO VOCABULARY",
            command=self.back_to_vocabulary
        )

        self.status_label.config(
            text="Quiz completed successfully!"
        )

        messagebox.showinfo(
            "Quiz Results",
            f"Your final score is {self.score} out of 5!"
        )
    def show_history(self):
        """Display previously saved lessons and quiz scores."""

        history = get_history()

        history_window = tk.Toplevel(self.window)
        history_window.title("Vocabulary Quest - History")
        history_window.geometry("500x400")

        title_label = tk.Label(
            history_window,
            text="STUDY HISTORY",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        if not history:
            tk.Label(
                history_window,
                text="No lessons saved yet."
            ).pack(pady=10)
            return

        
        for lesson in history:
            lesson_id, language, topic, score, date = lesson

            score_text = score if score is not None else "Not completed"

            tk.Button(
                history_window,
                text=f"{language} - {topic} | Score: {score_text} | {date}",
                width=60,
                command=lambda lid=lesson_id: self.show_saved_vocabulary(lid)
            ).pack(pady=5)

    def show_saved_vocabulary(self, lesson_id):
        """Display vocabulary from a previously saved lesson."""

        vocabulary = get_lesson_vocabulary(lesson_id)

        vocabulary_window = tk.Toplevel(self.window)
        vocabulary_window.title("Saved Vocabulary")
        vocabulary_window.geometry("600x500")

        title_label = tk.Label(
            vocabulary_window,
            text="SAVED VOCABULARY",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        for item in vocabulary:
            word, translation, example, sentence_translation = item

            word_text = (
                f"{word} - {translation}\n"
                f"Example: {example}\n"
                f"Translation: {sentence_translation}"
            )

            tk.Label(
                vocabulary_window,
                text=word_text,
                justify="left",
                wraplength=550
            ).pack(anchor="w", padx=15, pady=5)



    def back_to_vocabulary(self):
        """Return to the vocabulary display."""

        self.quiz_frame.pack_forget()
        self.options_frame.pack(pady=5)

        self.output.pack(pady=10)
        self.quiz_button.pack(pady=5)

        self.quiz_button.config(state=tk.NORMAL)
        self.status_label.config(
            text="You can review your vocabulary or take the quiz again."
        )


if __name__ == "__main__":
    app = VocabularyQuest()

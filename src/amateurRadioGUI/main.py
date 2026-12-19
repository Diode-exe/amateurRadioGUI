"""Main GUI module for the Amateur Radio practice test application.

Provides the `GUI` class which manages the main window, question flow,
user interactions, and opening auxiliary tools (calculators and references).
"""

import os
import tkinter as tk
from tkinter import messagebox
import random
import datetime
from typing import Literal

from utils.network_utils import NetworkUtils
from utils.answer_utils import AnswerUtils
from utils.question_utils import QuestionUtils
from calculators.calcs import Calculators
from reference.q_codes import QCodes

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Point precisely to the data folder
QUESTIONS_PATH = os.path.join(SCRIPT_DIR, "data", "questions.txt")
RANDOM_QUESTIONS_PATH = os.path.join(SCRIPT_DIR, "data", "random_questions.txt")

answer_utils = AnswerUtils()
question_utils = QuestionUtils()

class GUI:
    """Main application GUI for running the practice test.

    Responsibilities:
    - load question data and prepare a randomized subset
    - render the main Tkinter window and controls
    - handle answer selection, checking, and persistence of user answers
    """

    def __init__(self):
        """Initialize application state, load questions, and build the UI.

        Raises:
            FileNotFoundError: if the questions data file cannot be found.
        """
        # ------------------------
        self.calculators_frame = None
        self.calculators_button = None
        self.references_button = None
        self.dark_light_button = None
        self.question_label = None
        self.selected_answer = None
        self.choice_buttons = []
        self.qa_so_far_frame = None
        self.qa_so_far_var = None
        self.answer_so_far_label = None
        self.correct_so_far_var = None
        self.correct_so_far_label = None
        self.check_answer_button = None
        self.next_button = None
        self.timestamp = None
        # ------------------------
        self.correct_count = 0
        self.total_count = 0
        self.correct_answer_text = ""
        self.dark_mode = False
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                config = json.load(f)
                self.french_mode = config.get("french_mode", False)
        except FileNotFoundError:
            self.french_mode = False

        self.ui_text = {
            "app_title": {
                False: "Amateur Radio License Practice Test",
                True: "Test pratique de licence de radioamateur",
            },
            "open_calculators": {
                False: "Open Calculators",
                True: "Ouvrir les calculateurs",
            },
            "qcode_references": {
                False: "Q-code References",
                True: "References Q-code",
            },
            "toggle_theme": {
                False: "Toggle Dark/Light Mode",
                True: "Basculer Mode Sombre/Clair",
            },
            "questions_answered": {
                False: "Questions Answered: {count}",
                True: "Questions Repondues : {count}",
            },
            "correct_answers": {
                False: "Correct Answers: {count}",
                True: "Reponses Correctes : {count}",
            },
            "check_answer": {
                False: "Check Answer",
                True: "Verifier la reponse",
            },
            "next_question": {
                False: "Next Question",
                True: "Question suivante",
            },
            "no_selection_title": {
                False: "No selection",
                True: "Aucune selection",
            },
            "no_selection_msg": {
                False: "Please select an answer first.",
                True: "Veuillez d'abord selectionner une reponse.",
            },
            "selection_error_title": {
                False: "Selection error",
                True: "Erreur de selection",
            },
            "selection_error_msg": {
                False: "Invalid selection.",
                True: "Selection invalide.",
            },
            "result_title": {
                False: "Result",
                True: "Resultat",
            },
            "correct_msg": {
                False: "Correct!",
                True: "Correct!",
            },
            "wrong_msg": {
                False: "Wrong! The correct answer was: {answer}",
                True: "Incorrect! La bonne reponse etait : {answer}",
            },
            "file_error_title": {
                False: "File Error",
                True: "Erreur de fichier",
            },
            "file_error_msg": {
                False: "An error occurred while saving your answer: {error}",
                True: "Une erreur est survenue lors de la sauvegarde de votre reponse : {error}",
            },
            "test_complete_title": {
                False: "Test Complete",
                True: "Test termine",
            },
            "test_complete_msg": {
                False: "You've completed the test! Your score: {score}/100",
                True: "Vous avez termine le test! Votre score : {score}/100",
            },
            "quit_title": {
                False: "Quit",
                True: "Quitter",
            },
            "quit_msg": {
                False: "Do you want to quit?",
                True: "Voulez-vous quitter ?",
            },
            "unexpected_state_title": {
                False: "Something went wrong",
                True: "Un probleme est survenu",
            },
            "unexpected_state_msg": {
                False: "Both buttons are disabled (for some reason). Please try again.",
                True: "Les deux boutons sont desactives (pour une raison inconnue). Veuillez reessayer.",
            },
            "saved_question_prefix": {
                False: "Q",
                True: "Q",
            },
            "saved_selected_prefix": {
                False: "Selected",
                True: "Selectionnee",
            },
            "saved_correct_prefix": {
                False: "Correct",
                True: "Correcte",
            },
        }

        if not self.french_mode:
            # english mode
            self.question_index = 1
            self.correct_answer_index = 2
            self.four_answers_start_index = 2
            self.four_answers_end_index = 5
        else:
            self.question_index = 6
            self.correct_answer_index = 7
            self.four_answers_start_index = 7
            self.four_answers_end_index = 11
            # correct_answer = qa_derive_from[2].strip()
            # four_answers = qa_derive_from[2:6]

        try:
            with open(QUESTIONS_PATH, encoding="utf-8") as f:
                questions = [l for l in f.readlines() if l.strip()]
        except FileNotFoundError:
            if not self.french_mode:
                if messagebox.askyesno("File Not Found", "The questions.txt file was not found.\n"
                                    "Would you like the program to download it?\n"):
                    if messagebox.askyesnocancel("Download Questions", "Would you like basic or advanced questions?\n"
                                                "Yes for basic, No for advanced."):
                        url = "https://apc-cap.ic.gc.ca/datafiles/amat_basic_quest.zip"
                    else:
                        url = "https://apc-cap.ic.gc.ca/datafiles/amat_adv_quest.zip"

                    network_utils = NetworkUtils()
                    network_utils.download_questions(url)
                    with open(QUESTIONS_PATH, encoding="utf-8") as f:
                        questions = [l for l in f.readlines() if l.strip()]
            else:
                if messagebox.askyesno("Fichier introuvable", "Le fichier questions.txt est introuvable.\n"
                                    "Voulez-vous que le programme le télécharge ?\n"):
                    if messagebox.askyesnocancel("Télécharger les questions", "Voulez-vous des questions de base ou avancées ?\n"
                                                "Oui pour les questions de base, Non pour les avancées."):
                        url = "https://apc-cap.ic.gc.ca/datafiles/amat_basic_quest.zip"
                    else:
                        url = "https://apc-cap.ic.gc.ca/datafiles/amat_adv_quest.zip"

                    network_utils = NetworkUtils()
                    network_utils.download_questions(url)
                    with open(QUESTIONS_PATH, encoding="utf-8") as f:
                        questions = [l for l in f.readlines() if l.strip()]

        self.hundred_random_questions = random.sample(questions, 100)

        with open(RANDOM_QUESTIONS_PATH, "w", encoding="utf-8") as f:
            f.writelines(self.hundred_random_questions)

        self.timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

        self.current_question_index = 0

        self.root = tk.Tk()
        self.root.title(self.t("app_title"))
        self.root.geometry("500x400")
        self.root.state("zoomed")  # Start with zoomed window
        self.root.protocol("WM_DELETE_WINDOW", self.closer)

        self.bind_keys()
        self.bind_events()
        self.build_ui()

    def build_ui(self):
        """Construct the main window UI elements."""
        self.calculators_frame = tk.Frame(self.root)
        self.calculators_frame.pack(pady=10)

        # self.calculators = Calculators(self)
        self.calculators_button = tk.Button(self.calculators_frame, text=self.t("open_calculators"), command=self.open_calculators)
        self.calculators_button.pack()

        self.references_button = tk.Button(self.calculators_frame, text=self.t("qcode_references"), command=self.open_references)
        self.references_button.pack(pady=5)

        self.dark_light_button = tk.Button(self.calculators_frame, text=self.t("toggle_theme"), command=self.toggle_dark_light_mode)
        self.dark_light_button.pack(pady=5, side="right")

        self.question_label = tk.Label(self.root, text="", wraplength=400, font=("Arial", 14))
        self.question_label.pack(pady=20)

        self.selected_answer = tk.StringVar(value="")
        self.choice_buttons = []
        for i in range(4):
            btn = tk.Radiobutton(self.root, text="", variable=self.selected_answer, value=str(i), font=("Arial", 12))
            btn.pack(anchor="w")
            self.choice_buttons.append(btn)
        self.choice_buttons[0].config(state="normal")

        self.qa_so_far_frame = tk.Frame(self.root)
        self.qa_so_far_frame.pack(pady=10)
        self.qa_so_far_var = tk.StringVar(self.qa_so_far_frame, value=self.t("questions_answered", count=0))
        self.answer_so_far_label = tk.Label(self.qa_so_far_frame, textvariable=self.qa_so_far_var, font=("Arial", 12))
        self.answer_so_far_label.pack(side="left", padx=10)

        self.correct_so_far_var = tk.StringVar(self.qa_so_far_frame, value=self.t("correct_answers", count=0))
        self.correct_so_far_label = tk.Label(self.qa_so_far_frame, textvariable=self.correct_so_far_var, font=("Arial", 12))
        self.correct_so_far_label.pack(side="left", padx=10)

        self.check_answer_button = tk.Button(self.root, text=self.t("check_answer"), command=self.check_answer)
        self.check_answer_button.pack(pady=10)

        self.next_button = tk.Button(self.root, text=self.t("next_question"), command=self.show_random_question)
        self.next_button.pack(pady=10)

        self.show_random_question()

    def t(self, key, **kwargs):
        """Return localized UI text for the current mode."""
        text = self.ui_text[key][self.french_mode]
        if kwargs:
            return text.format(**kwargs)
        return text

    def show_random_question(self):
        """Display the next question and present shuffled answer choices.

        This method updates the question label and radiobuttons with a new
        question taken from the pre-selected randomized list. The correct
        answer text is stored for later comparison in `check_answer()`.
        """
        self.check_answer_button.config(state="normal")
        self.next_button.config(state="disabled")
        # line to derive question and answer from
        # qa_derive_from = random.choice(self.hundred_random_questions).split(";")
        qa_derive_from = self.hundred_random_questions[self.current_question_index].split(";")
        print(f"DEBUG: qa_derive_from = {qa_derive_from}")  # Debug print to check the structure of the question data
        question = qa_derive_from[self.question_index].strip()
        print(f"DEBUG: question = {question}")  # Debug print to check the extracted question
        correct_answer = qa_derive_from[self.correct_answer_index].strip()
        print(f"DEBUG: correct_answer = {correct_answer}")  # Debug print to check the extracted correct answer
        four_answers = qa_derive_from[self.four_answers_start_index:self.four_answers_end_index]
        print(f"DEBUG: four_answers = {four_answers}")  # Debug print to check the extracted answer choices

        # Load the first question into the UI 
        # applying the returned data to widgets).
        self.load_question()

    def load_question(self):
        """Fetch question data from `question_utils` and apply to widgets.

        This method keeps all GUI updates local to the `GUI` class and
        advances `self.current_question_index` after successfully loading
        a question.
        """
        data = question_utils.get_question(self.hundred_random_questions, self.current_question_index)
        if not data:
            return

        self.question_label.config(text=data["question"])
        shuffled = data["choices"]
        self.correct_answer_text = data["correct"]
        # Clear selection and update radiobuttons
        self.selected_answer.set("")
        for i, btn in enumerate(self.choice_buttons):
            btn.config(text=shuffled[i])
            btn.deselect()

    def check_answer(self):
        """Evaluate the selected answer, show feedback, and save the result.

        Compares the user's selection to the stored correct answer, updates
        score counters, writes a record to a per-run answers file, and
        advances internal indices so the next question can be shown.
        """
        sel = self.selected_answer.get()
        if not sel:
            messagebox.showwarning(self.t("no_selection_title"), self.t("no_selection_msg"))
            return
        try:
            selected_index = int(sel)
        except ValueError:
            messagebox.showwarning(self.t("selection_error_title"), self.t("selection_error_msg"))
            return
        # print(selected_index)
        if self.french_mode:
            selected_index -= 8 # french mode buttons are index 8-11 in the questions and we grab directly from the questions, but because they go into the list as 0-3, we subtract 8
        selected_answer_text = self.choice_buttons[selected_index].cget("text").strip()
        correct_answer_text = self.correct_answer_text.strip()

        if selected_answer_text == correct_answer_text:
            messagebox.showinfo(self.t("result_title"), self.t("correct_msg"))
            self.correct_count += 1
            self.check_answer_button.config(state="disabled")
            self.next_button.config(state="normal")
        else:
            messagebox.showinfo(self.t("result_title"), self.t("wrong_msg", answer=correct_answer_text))
            self.check_answer_button.config(state="disabled")
            self.next_button.config(state="normal")

        try:
            os.makedirs(os.path.join(SCRIPT_DIR, "data", "user_answers"), exist_ok=True)
            with open(os.path.join(SCRIPT_DIR, "data", "user_answers", f"user_answers_{self.timestamp}.txt"), "a", encoding="utf-8") as f:
                f.write(f"{self.t('saved_question_prefix')}: {self.question_label.cget('text')}\n")
                f.write(f"{self.t('saved_selected_prefix')}: {selected_answer_text}\n")
                f.write(f"{self.t('saved_correct_prefix')}: {correct_answer_text}\n\n")
                f.write("-" * 40 + "\n\n")
        except Exception as e:
            messagebox.showerror(self.t("file_error_title"), self.t("file_error_msg", error=e))

        self.total_count += 1
        self.current_question_index += 1
        self.qa_so_far_var.set(self.t("questions_answered", count=self.total_count))
        self.correct_so_far_var.set(self.t("correct_answers", count=self.correct_count))
        self.next_button.config(state="normal")
        if self.total_count >= 100:
            messagebox.showinfo(self.t("test_complete_title"), self.t("test_complete_msg", score=self.correct_count))
            self.check_answer_button.config(state="disabled")
            self.next_button.config(state="disabled")

    def open_calculators(self):
        """Open the calculators window (delegates to `Calculators`)."""
        Calculators(self)

    def open_references(self):
        """Open the Q-code reference window (delegates to `QCodes`)."""
        QCodes(self)

    def closer(self):
        """Prompt the user for confirmation and close the application."""
        if messagebox.askyesno(self.t("quit_title"), self.t("quit_msg")):
            self.root.destroy()

    def enter_check_next(self, _event):
        """Handle the Enter key to either check the current answer or go next.

        Bound to the root window; chooses the appropriate action depending on
        which buttons are enabled.
        """
        if self.check_answer_button['state'] == 'normal':
            try:
                self.user_clicks_check()
            except Exception as e:
                print(f"Error in user_clicks_check: {e}")
                messagebox.showerror("Error", "An error occurred while checking the answer. Please try again.")

        elif self.next_button['state'] == 'normal':
            # Load the next question (GUI handles UI updates).
            self.load_question()
        else:
            # This case should not happen, but just in case both buttons are disabled, we can show a warning
            # hopefully this fixes a bug with the Enter key not working after switching windows
            messagebox.showwarning(self.t("unexpected_state_title"), self.t("unexpected_state_msg"))

    def toggle_dark_light_mode(self):
        """Toggle between dark and light mode for the application."""
        if self.dark_mode:
            # Switch to light mode
            self.root.config(bg="SystemButtonFace")
            self.question_label.config(bg="SystemButtonFace", fg="black")
            for btn in self.choice_buttons:
                btn.config(bg="SystemButtonFace", fg="black", selectcolor="SystemButtonFace")
            self.qa_so_far_frame.config(bg="SystemButtonFace")
            self.answer_so_far_label.config(bg="SystemButtonFace", fg="black")
            self.correct_so_far_label.config(bg="SystemButtonFace", fg="black")
            self.calculators_frame.config(bg="SystemButtonFace")
            self.calculators_button.config(bg="SystemButtonFace", fg="black")
            self.q_codes_button.config(bg="SystemButtonFace", fg="black")
            self.dark_light_button.config(bg="SystemButtonFace", fg="black")
        else:
            # Switch to dark mode
            self.root.config(bg="#2e2e2e")
            self.question_label.config(bg="#2e2e2e", fg="white")
            for btn in self.choice_buttons:
                btn.config(bg="#2e2e2e", fg="white", selectcolor="#4d4d4d")
            self.qa_so_far_frame.config(bg="#2e2e2e")
            self.answer_so_far_label.config(bg="#2e2e2e", fg="white")
            self.correct_so_far_label.config(bg="#2e2e2e", fg="white")
            self.calculators_frame.config(bg="#2e2e2e")
            self.calculators_button.config(bg="#4d4d4d", fg="white")
            self.q_codes_button.config(bg="#4d4d4d", fg="white")
            self.dark_light_button.config(bg="#4d4d4d", fg="white")
        self.dark_mode = not self.dark_mode

    def on_answer_checked(self, event=None):
        """Runs immediately after an answer is verified."""
        print("on_answer_checked handler called")
        self.total_count += 1
        self.qa_so_far_var.set(f"Questions Answered: {self.total_count}")
        self.correct_so_far_var.set(f"Correct Answers: {self.correct_count}")

        self.check_answer_button.config(state='disabled')
        # Ensure the visual contrast is clear on platforms/themes where
        # disabled buttons may look similar to enabled ones.
        self.check_answer_button.config(fg="grey")
        self.next_button.config(state='normal', fg="black")

        if self.total_count >= 100:
            messagebox.showinfo("Test Complete", f"You've completed the test! Your score: {self.correct_count}/100")
            self.check_answer_button.config(state="disabled")
            self.next_button.config(state="disabled")

        self.next_button.focus_set()  # Automatically shifts focus to the active button!
        # Force the UI to refresh so state changes are visible immediately
        try:
            self.root.update_idletasks()
        except Exception:
            pass

    def on_next_question(self, event=None):
        """Runs immediately when a fresh question loads."""
        print("on_next_question handler called")
        self.check_answer_button.config(state='normal', fg="black")
        self.next_button.config(state='disabled', fg="grey")
        self.check_answer_button.focus_set()  # Shifts focus back to the check button!
        try:
            self.root.update_idletasks()
        except Exception:
            pass

    def correct_answer(self, event=None):
        """Handle logic for when the user selects the correct answer."""
        messagebox.showinfo("Result", "Correct!")
        self.correct_count += 1
    
    def user_clicks_check(self):
        """Safely reads the selection and passes it to the utility file."""
        if not self.selected_answer.get():
            messagebox.showwarning("No Selection", "Please select an answer before checking.")
            return

        chosen_idx = int(self.selected_answer.get())
        chosen_text = self.choice_buttons[chosen_idx].cget("text").strip()

        answer_utils.check_answer(
            root_ref=self.root,
            sel_ref=chosen_text,
            correct_answer_text=self.correct_answer_text,
            question_text=self.question_label.cget("text"),
            script_dir_ref=SCRIPT_DIR,
            timestamp_ref=self.timestamp
        )

if __name__ == "__main__":
    gui = GUI()
    gui.root.protocol("WM_DELETE_WINDOW", gui.closer)
    gui.root.mainloop()

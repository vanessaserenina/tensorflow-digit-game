#inspiration URL: https://quickdraw.withgoogle.com/
import tkinter as tk
import numpy as np
import tensorflow as tf
import random

class DrawingApp:
    def __init__(self, master):
        self.master = master
        self.model = tf.keras.models.load_model('model_training.h5')

        self.canvas_size = 280
        self.cell_size = self.canvas_size // 28
        self.total_time = 60
        self.remaining_time = self.total_time
        self.score = 0
        self.game_over = False

        self.target_digit = random.randint(0, 9)
        self.drawing = np.zeros((28, 28), dtype=np.uint8)
        self.timer = None
        self.paused = False

        self.create_widgets()
        self.show_difficulty_menu()
        self.load_feedback_data()

    def create_widgets(self):
        self.canvas = tk.Canvas(self.master, width=self.canvas_size, height=self.canvas_size, bg="white")
        self.canvas.grid(row=0, column=0, columnspan=3, padx=10, pady=10)
        self.canvas.bind("<B1-Motion>", self.draw)

        self.feedback_button = tk.Button(self.master, text="Feedback", command=self.get_user_feedback,
                                         font=("Arial", 12))
        self.feedback_button.grid(row=2, column=0, padx=10, pady=10, sticky="w")

        self.next_button = tk.Button(self.master, text="Next Question", command=self.next_question, font=("Arial", 16))
        self.next_button.grid(row=2, column=1, padx=10, pady=10)

        self.restart_button = tk.Button(self.master, text="Restart", command=self.restart_game, font=("Arial", 12))
        self.restart_button.grid(row=2, column=2, padx=10, pady=10, sticky="e")

        self.score_label = tk.Label(self.master, text="Score: 0", font=("Arial", 16))
        self.timer_label = tk.Label(self.master, text=f"Time left: {self.remaining_time}s", font=("Arial", 16),
                                    fg="red")
        self.instruction_label = tk.Label(self.master, text=f"Draw the digit: {self.target_digit}", font=("Arial", 20),
                                          fg="blue")

        self.submission_label = tk.Label(self.master, text ="Click 'enter' to submit", font=("Arial", 12), fg="orange")
        self.score_label.grid(row=6, column=0, columnspan=3, pady=10)
        self.timer_label.grid(row=5, column=0, columnspan=3, pady=10)
        self.instruction_label.grid(row=4, column=0, columnspan=3, pady=10)
        self.submission_label.grid(row=3, column = 0, columnspan=3, pady=10)

        self.master.bind("<Return>", lambda event: self.check_digit())
        
    def show_difficulty_menu(self):
        difficulty_window = tk.Toplevel(self.master)
        difficulty_window.title("Select Difficulty")
        difficulty_window.grab_set()

        def on_close():
            self.master.destroy()

        difficulty_window.protocol("WM_DELETE_WINDOW", on_close)

        label = tk.Label(difficulty_window, text="Choose Difficulty", font=("Arial", 16))
        label.pack(pady=10)

        def set_difficulty(difficulty):
            if difficulty == "Easy":
                self.total_time = 60
            elif difficulty == "Medium":
                self.total_time = 40
            elif difficulty == "Hard":
                self.total_time = 20
            self.remaining_time = self.total_time

            difficulty_window.destroy()

        easy_button = tk.Button(difficulty_window, text="Easy", command=lambda: set_difficulty("Easy"),
                                font=("Arial", 14))
        medium_button = tk.Button(difficulty_window, text="Medium", command=lambda: set_difficulty("Medium"),
                                  font=("Arial", 14))
        hard_button = tk.Button(difficulty_window, text="Hard", command=lambda: set_difficulty("Hard"),
                                font=("Arial", 14))

        easy_button.pack(fill="x", pady=5, padx=20)
        medium_button.pack(fill="x", pady=5, padx=20)
        hard_button.pack(fill="x", pady=5, padx=20)
        self.master.wait_window(difficulty_window)
        self.start_timer()

    def start_timer(self):
        if not hasattr(self, 'timer_label'):
            self.timer_label = tk.Label(self.master, text=f"Time left: {self.remaining_time}s", font=("Arial", 16),
                                        fg="red")
            self.timer_label.grid(row=5, column=0, columnspan=3, pady=10)

        if not hasattr(self, 'paused'):
            self.paused = False

        if self.remaining_time > 0 and not self.paused:
            self.timer_label.config(text=f"Time left: {self.remaining_time}s")
            self.remaining_time -= 1
            self.timer = self.master.after(1000, self.start_timer)
        elif self.remaining_time == 0:
            self.end_game()

    def end_game(self):
        self.timer_label.config(text="Time's up!")
        self.instruction_label.config(text=f"Game Over! Final Score: {self.score}", fg="green")
        self.clear_canvas()
        self.disable_buttons()
        self.next_button.config(state=tk.DISABLED)
        self.canvas.unbind("<B1-Motion>")
        self.game_over = True

        self.restart_button.config(state=tk.NORMAL)

    def disable_buttons(self):
        self.feedback_button.config(state=tk.DISABLED)

    def draw(self, event):
        if self.game_over:
            return
        x, y = event.x // self.cell_size, event.y // self.cell_size
        if 0 <= x < 28 and 0 <= y < 28:
            self.drawing[y][x] = 255
            self.canvas.create_rectangle(
                x * self.cell_size,
                y * self.cell_size,
                (x + 1) * self.cell_size,
                (y + 1) * self.cell_size,
                fill="black",
            )

    def clear_canvas(self):
        self.drawing.fill(0)
        self.canvas.delete("all")

    def check_digit(self):
        if self.game_over:
            return
        predicted_digit = self.predict_digit(self.drawing)
        if predicted_digit == -1:
            self.instruction_label.config(text="Please write the digit", fg="orange")
            self.master.after(1000, self.retry_same_question)
        elif predicted_digit == self.target_digit:
            self.score += 10
            self.score_label.config(text=f"Score: {self.score}")
            self.instruction_label.config(text="Correct!", fg="green")
        else:
            self.instruction_label.config(text="Wrong!", fg="red")
            self.master.after(1000, self.retry_same_question)

    def retry_same_question(self):
        self.clear_canvas()
        self.instruction_label.config(text=f"Draw the digit: {self.target_digit}", fg="blue")

    def prepare_next_digit(self):
        self.clear_canvas()
        self.target_digit = random.randint(0, 9)
        self.instruction_label.config(text=f"Draw the digit: {self.target_digit}", fg="blue")

    def pause_timer(self):
        if self.timer:
            self.master.after_cancel(self.timer)
            self.timer = None
            self.paused = True

    def resume_timer(self):
        self.paused = False
        self.start_timer()

    def restart_game(self):
        if self.timer:
            self.master.after_cancel(self.timer)

        self.score = 0
        self.remaining_time = self.total_time
        self.target_digit = random.randint(0, 9)
        self.drawing.fill(0)
        self.clear_canvas()
        self.score_label.config(text="Score: 0")
        self.timer_label.config(text=f"Time left: {self.remaining_time}s")
        self.instruction_label.config(text=f"Draw the digit: {self.target_digit}")
        self.feedback_button.config(state=tk.NORMAL)
        self.next_button.config(state=tk.NORMAL)

        self.game_over = False
        self.paused = False

        self.canvas.bind("<B1-Motion>", self.draw)
        self.master.bind("<Return>", lambda event: self.check_digit())

        self.show_difficulty_menu()
        self.start_timer()

    def next_question(self):
        self.prepare_next_digit()

    def load_feedback_data(self):
        try:
            data = np.load('feedback_data.npz')
            self.user_feedback_data = {
                "images": data["images"].tolist(),
                "labels": data["labels"].tolist()
            }
            print("Feedback data loaded successfully!")
        except FileNotFoundError:
            self.user_feedback_data = {"images": [], "labels": []}
            print("No feedback data found.")

    def get_user_feedback(self):
        self.pause_timer()

        feedback_window = tk.Toplevel(self.master)
        feedback_window.title("Feedback")

        label = tk.Label(feedback_window, text="What was the correct digit?", font=("Arial", 14))
        label.pack(pady=10)

        entry = tk.Entry(feedback_window, font=("Arial", 14))
        entry.pack(pady=5)

        error_label = tk.Label(feedback_window, text="", fg="red", font=("Arial", 12))
        error_label.pack()

        def submit_feedback():
            correct_label = entry.get()
            if correct_label.isdigit() and 0 <= int(correct_label) <= 9:
                self.update_training_data(self.drawing, int(correct_label))
                feedback_window.destroy()
                self.resume_timer()
                self.prepare_next_digit()
            else:
                error_label.config(text="Please enter a valid digit between 0 and 9.")

        submit_button = tk.Button(feedback_window, text="Submit", command=submit_feedback, font=("Arial", 14))
        submit_button.pack(pady=10)

    def update_training_data(self, drawing, correct_label):
        if not hasattr(self, "user_feedback_data"):
            self.user_feedback_data = {"images": [], "labels": []}

        self.user_feedback_data["images"].append(drawing)
        self.user_feedback_data["labels"].append(correct_label)

        with open('feedback_data.npz', 'wb') as f:
            np.savez(f, images=self.user_feedback_data["images"], labels=self.user_feedback_data["labels"])

        self.retrain_model()

    def retrain_model(self):
        if len(self.user_feedback_data["images"]) > 0:
            new_images = np.array(self.user_feedback_data["images"]).reshape(-1, 28, 28, 1) / 255.0
            new_labels = np.array(self.user_feedback_data["labels"])

            self.model.compile(optimizer=tf.keras.optimizers.Adam(), loss='sparse_categorical_crossentropy', metrics=['accuracy'])
            self.model.fit(new_images, new_labels, epochs=1, verbose=1)
            self.model.save("model_training.h5")
            print("Model retrained with feedback data!")

    def predict_digit(self, drawing):
        if not np.any(drawing):
            return -1
        drawing = np.array(drawing).reshape((1, 28, 28, 1)) / 255.0
        prediction = self.model.predict(drawing)
        return np.argmax(prediction)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Digit Drawing Game")
    app = DrawingApp(root)
    root.mainloop()

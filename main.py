import customtkinter as ctk
import tkinter as tk
import random as rnd
import time


def generate_game(difficulty="easy"):
    little_pole = 3
    pole = 9
    def random(r, c):
        return (little_pole*(r % little_pole)+r//little_pole+c) % pole
    def random_raskladok(s):
        return rnd.sample(s, len(s))  
    rBase = range(little_pole)
    rows = [g*little_pole + r for g in random_raskladok(rBase) for r in random_raskladok(rBase)]
    cols = [g*little_pole + c for g in random_raskladok(rBase) for c in random_raskladok(rBase)]
    nums = random_raskladok(range(1, pole+1))
    reshennoe = [[nums[random(r, c)] for c in cols] for r in rows]
    pustie = {"easy": 30, "norm": 40, "nevozmozhno": 50}[difficulty]
    nado_reshit = [row[:] for row in reshennoe]
    for p in rnd.sample(range(pole*pole), pustie):  
        nado_reshit[p//pole][p % pole] = 0
    return nado_reshit, reshennoe


class SudokuApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Судоку")
        self.geometry("1000x850")
        self.resizable(False, False)
        self.slozhnost = tk.StringVar(value="easy")
        self.cells = []
        self.selected_cell = None
        self.solution = None
        self.mistakes_count = 0
        self.start_time = time.time()
        up_panel = ctk.CTkFrame(self)
        up_panel.pack(pady=10)
        ctk.CTkLabel(up_panel, text="Сложность:").pack(side="left", padx=10)

        for diff in ["easy", "norm", "nevozmozhno"]:
            ctk.CTkRadioButton(up_panel, text=diff.capitalize(), variable=self.slozhnost, value=diff).pack(side="left")

        self.timer = ctk.CTkLabel(up_panel, text="00:00")
        self.timer.pack(side="right", padx=20)
        self.mistakes = ctk.CTkLabel(up_panel, text="Ошибки: 0/3")
        self.mistakes.pack(side="right", padx=10)
        self.main_ramka = ctk.CTkFrame(self)
        self.main_ramka.pack(pady=10)
        self.ninexnine = ctk.CTkFrame(self.main_ramka)
        self.ninexnine.grid(row=0, column=0, padx=10)
        self.bok_panel = ctk.CTkFrame(self.main_ramka)
        self.bok_panel.grid(row=0, column=1, padx=10)
        self.button_frame = ctk.CTkFrame(self.bok_panel)
        self.button_frame.pack(pady=10)
        for num in range(1, 10):
            btn = ctk.CTkButton(self.button_frame, text=str(num), width=50,
                                command=lambda n=num: self.insert_number(n))
            btn.grid(row=(num-1)//3, column=(num-1)%3, padx=2, pady=2)
        ctk.CTkButton(self.bok_panel, text="Показать решение", command=self.show_solution).pack(pady=5)
        ctk.CTkButton(self.bok_panel, text="Проверить", command=self.check_result).pack(pady=5)
        ctk.CTkButton(self.bok_panel, text="Новая игра", command=self.start_game).pack(pady=5)

        self.start_game()
        self.rabota_taimera()

    def start_game(self):
        for widget in self.ninexnine.winfo_children():
            widget.destroy()
        self.cells.clear()
        self.mistakes_count = 0
        self.start_time = time.time()
        self.mistakes.configure(text="Ошибки: 0/3")
        puzzle, solution = generate_game(self.slozhnost.get())
        self.solution = solution

        for r in range(9):
            row_cells = []
            for c in range(9):
                val = puzzle[r][c]
                entry = ctk.CTkEntry(self.ninexnine, width=55, height=55,
                                     justify="center", font=("Arial", 16))
                entry.grid(row=r, column=c, padx=1, pady=1)
                entry.configure(border_width=2, border_color="black")
                if val != 0:
                    entry.insert(0, str(val))
                    entry.configure(state="readonly")
                else:
                    entry.bind("<FocusIn>", lambda e, row=r, col=c: self.rgb_linii(row, col))
                    entry.bind("<Key>", self.vvod)
                row_cells.append(entry)
            self.cells.append(row_cells)

    def rgb_linii(self, row, col):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].configure(border_color="black")
        for c in range(9):
            self.cells[row][c].configure(border_color="red")
        for r in range(9):
            self.cells[r][col].configure(border_color="red")
        start_row, start_col = (row//3)*3, (col//3)*3
        for r in range(start_row, start_row+3):
            for c in range(start_col, start_col+3):
                self.cells[r][c].configure(border_color="red")
        self.selected_cell = (row, col)

    def insert_number(self, number):
        if self.selected_cell:
            r, c = self.selected_cell
            cell = self.cells[r][c]
            if str(cell.cget("state")) == "normal":
                cell.delete(0, "end")
                cell.insert(0, str(number))
                self.check_cell(r, c)

    def vvod(self, event):
        if event.char in "123456789" and self.selected_cell:
            r, c = self.selected_cell
            cell = self.cells[r][c]
            if str(cell.cget("state")) == "normal":
                cell.delete(0, "end")
                cell.insert(0, event.char)
                self.check_cell(r, c)

    def check_cell(self, r, c):
        val = self.cells[r][c].get()
        if val and int(val) != self.solution[r][c]:
            self.mistakes_count += 1
            self.mistakes.configure(text=f"Ошибки: {self.mistakes_count}/3")
            if self.mistakes_count >= 3:
                self.konetc()

    def konetc(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].configure(state="readonly")
        ctk.CTkLabel(self.bok_panel, text="Игра окончена!").pack(pady=5)
        self.selected_cell = None

    def show_solution(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].configure(state="normal")
                self.cells[r][c].delete(0, "end")
                self.cells[r][c].insert(0, str(self.solution[r][c]))
                self.cells[r][c].configure(state="readonly")

    def check_result(self):
        correct = True
        for r in range(9):
            for c in range(9):
                val = self.cells[r][c].get()
                if val == "" or int(val) != self.solution[r][c]:
                    correct = False
        msg = "Все правильно!" if correct else "Допущены ошибки!"
        ctk.CTkLabel(self.bok_panel, text=msg).pack(pady=5)

    def rabota_taimera(self):
        elapsed = int(time.time() - self.start_time)
        mins, secs = divmod(elapsed, 60)
        self.timer.configure(text=f"{mins:02}:{secs:02}")
        self.after(1000, self.rabota_taimera)

if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    app = SudokuApp()
    app.mainloop()

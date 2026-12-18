import tkinter as tk
from tkinter import ttk
from fractions import Fraction
import numpy as np

APP_NAME = "MathRix Calculator"
DESCRIPTION = ("A matrix calculator that solves addition, subtraction, "
               "multiplication, transpose, inverse,  determinants, and scalar.")
BG, BOX, BTN, BLUE = "#5A97EB", "#DEE8BA", "#E2E1C8", "#3E8BF7"
TEXT, ERR, GRAY = "#2E1A07", "#7B2E2B", "#B3B3B3"
DARK = "#EAE99A"
SIZES = ["1x1", "2x2", "3x3", "4x4"]
ONE_MATRIX = ("transpose", "inverse", "determinant", "scalar")
OPERATION_NAMES = {"add": "Addition (A + B)", "subtract": "Subtraction (A - B)",
                   "multiply": "Multiplication (A x B)", "transpose": "Transpose",
                   "inverse": "Inverse", "determinant": "Determinant", "scalar": "Scalar"}

# ---------- WINDOW ----------
root = tk.Tk()
root.title(APP_NAME)
root.geometry("1000x770")
root.configure(bg=BG)
root.resizable(False, False)

tk.Label(root, text=APP_NAME, font=("Bauhaus 93", 40, "bold"),
         bg=BG, fg=DARK).pack(pady=(10, 0))
tk.Label(root, text=DESCRIPTION, font=("Amasis MT Pro Medium", 14),
         bg=BG, fg=DARK).pack()


top_bar = tk.Frame(root, bg=BG)
top_bar.pack(pady=10)
main = tk.Frame(root, bg=BG)
main.pack(pady=5)


def make_box(title_text):
    """Builds one box with a border and a title. Used 3 times."""
    box = tk.Frame(main, bg=BOX, highlightbackground=TEXT,
                   highlightthickness=2, width=290, height=430)
    box.pack_propagate(False)
    box.pack(side="left", padx=10)
    tk.Label(box, text=title_text, font=("Arial", 14, "bold"),
             bg=BOX, fg=TEXT).pack(pady=5)
    return box


box_a, box_b, box_result = make_box("MATRIX A"), make_box("MATRIX B"), make_box("RESULT")


entries_a, entries_b = [], []
current = {"op": None, "which": None}
op_buttons = []

#  SIZE DROPDOWN + NUMBER BOXES 
size_a = ttk.Combobox(box_a, values=SIZES, state="readonly", width=8)
size_b = ttk.Combobox(box_b, values=SIZES, state="disabled", width=8)
row_a, row_b = tk.Frame(box_a, bg=BOX), tk.Frame(box_b, bg=BOX)
grid_a, grid_b = tk.Frame(row_a, bg=BOX), tk.Frame(row_b, bg=BOX)
for combo in (size_a, size_b):
    combo.set("2x2")
    combo.pack()
for row, grid in ((row_a, grid_a), (row_b, grid_b)):
    row.pack(pady=10)
    grid.pack(side="left")


#  SCALAR (k) BOX 
def make_n_box(parent):
    """Creates the scalar box. It stays hidden until Scalar is clicked."""
    frame = tk.Frame(parent, bg=BOX)
    tk.Label(frame, text="n =", bg=BOX, fg=TEXT).pack()
    entry = tk.Entry(frame, width=4, justify="center", font=("Arial", 12))
    entry.pack()
    return frame, entry


n_frame_a, n_a = make_n_box(row_a)
n_frame_b, n_b = make_n_box(row_b)


def draw_grid(grid_frame, entries, n):
    """Deletes the old number boxes and draws a new n x n grid of Entry boxes."""
    for widget in grid_frame.winfo_children():
        widget.destroy()
    entries.clear()
    for r in range(n):
        entries.append([])
        for c in range(n):
            e = tk.Entry(grid_frame, width=5, justify="center",
                         font=("Arial", 12), disabledbackground=GRAY)
            e.grid(row=r, column=c, padx=3, pady=3)
            entries[r].append(e)


def update_enabled():
    """Grays out the matrix that the chosen operation does not use."""
    one = current["op"] in ONE_MATRIX
    use = {"A": not (one and current["which"] == "B"),
           "B": not (one and current["which"] == "A")}
    for name, entries in (("A", entries_a), ("B", entries_b)):
        for row in entries:
            for e in row:
                e.config(state="normal" if use[name] else "disabled")


def change_size(event=None):
    """Runs when a new size is picked from the dropdown."""
    n = int(size_a.get()[0])
    size_b.set(size_a.get())
    draw_grid(grid_a, entries_a, n)
    draw_grid(grid_b, entries_b, n)
    update_enabled()
    show_message("")


size_a.bind("<<ComboboxSelected>>", change_size)


# ---------- RESULT BOX ----------
result_frame = tk.Frame(box_result, bg=BOX)
result_frame.pack(pady=10)
steps_label = tk.Label(box_result, text="", font=("Arial", 10), bg=BOX,
                       fg=TEXT, wraplength=260, justify="center")
steps_label.pack(pady=5)


def show_message(text, error=False, steps=""):
    """Clears the result box and shows a message (error color if error=True)."""
    for w in result_frame.winfo_children():
        w.destroy()
    if text:
        tk.Label(result_frame, text=text, font=("Arial", 13, "bold"), bg=BOX,
                 fg=ERR if error else TEXT, wraplength=250).pack(pady=20)
    steps_label.config(text=steps)


def check_inputs(entries):
    """Makes sure every box is filled with a valid number. Shows a friendly error if not."""
    for row in entries:
        for e in row:
            text = e.get().strip()
            if text == "":
                raise ValueError("Oops laman muna bago calculate")
            try:
                Fraction(text)
            except (ValueError, ZeroDivisionError):
                raise ValueError("Oops! Number lang po ")


# ---------- OPERATION BUTTONS ----------
def update_n_boxes():
    """Shows the scalar box on the left side of the grid only for Scalar."""
    for name, frame, grid in (("A", n_frame_a, grid_a), ("B", n_frame_b, grid_b)):
        if current["op"] == "scalar" and current["which"] == name:
            frame.pack(side="left", padx=(0, 8), before=grid)
        else:
            frame.pack_forget()


def select_op(op, which, button):
    """Saves the chosen operation and turns its button blue."""
    current["op"], current["which"] = op, which
    for b in op_buttons:
        b.config(bg=BTN)
    button.config(bg=BLUE)
    update_enabled()
    update_n_boxes()


def make_op_button(parent, text, op, which):
    """Creates one operation button."""
    btn = tk.Button(parent, text=text, bg=BTN, fg=TEXT, relief="solid",
                    font=("Arial", 9, "bold"), cursor="hand2",
                    activebackground=BLUE)
    btn.config(command=lambda: select_op(op, which, btn))
    btn.pack(side="left", padx=3, pady=3)
    op_buttons.append(btn)


# Top bar: operations that need BOTH matrices
for label, op in (("Addition", "add"), ("Subtraction", "subtract"),
                  ("Multiplication", "multiply")):
    make_op_button(top_bar, label, op, None)

# Operations that need ONE matrix
for box, which in ((box_a, "A"), (box_b, "B")):
    frame = tk.Frame(box, bg=BOX)
    frame.pack(side="bottom", pady=10)
    for i, label in enumerate(("Transpose", "Inverse", "Determinant", "Scalar")):
        btn = tk.Button(
            frame,
            text=label,
            bg=BTN,
            fg=TEXT,
            relief="solid",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            activebackground=BLUE,
            width=11,
        )
        btn.config(command=lambda op=label.lower(), w=which, b=btn: select_op(op, w, b))
        btn.grid(row=i // 2, column=i % 2, padx=3, pady=3)
        op_buttons.append(btn)


def read_matrix(entries):
    """Turns the Entry boxes into a list of rows of Fractions."""
    return [[Fraction(e.get().strip()) for e in row] for row in entries]


# Transpose
def transpose(m):
    """Swaps rows and columns."""
    return [list(row) for row in zip(*m)]


# Scalar
def scalar_multiply(m, n):
    """Multiplies every element in matrix m by scalar n."""
    k = Fraction(str(n).strip())
    return [[k * val for val in row] for row in m]


def show_matrix(m, steps=""):
    """Draws a result matrix in the RESULT box."""
    for w in result_frame.winfo_children():
        w.destroy()
    for r, row in enumerate(m):
        for c, v in enumerate(row):
            tk.Label(result_frame, text=str(v), font=("Arial", 13, "bold"),
                     bg=BOX, fg=TEXT, width=5).grid(row=r, column=c, padx=2, pady=2)
    steps_label.config(text=steps)

def inverse(x):
    if len(x) != len(x[0]):
        raise ValueError("Matrix must be square!")

    try:
        return np.linalg.inv(x).tolist()
    except np.linalg.LinAlgError:
        raise ValueError("Matrix has no inverse!")

#  CALCULATE
def calculate():
    op, name = current["op"], current["which"]
    if op is None:
        show_message("Please choose an operation first!", True)
        return
    try:
        if op in ONE_MATRIX:
            if op == "scalar":
                check_inputs([[n_a if name == "A" else n_b]])
            entries = entries_a if name == "A" else entries_b
            check_inputs(entries)

            if op == "transpose":
                m = read_matrix(entries)
                show_matrix(transpose(m))
            elif op == "inverse":
                m = read_matrix(entries)
                inv = inverse([[float(v) for v in row] for row in m])
                show_matrix([[round(v, 4) for v in row] for row in inv])
            else:
                show_message(f"{OPERATION_NAMES[op]} is not built yet.", True)
        else:
            check_inputs(entries_a)
            check_inputs(entries_b)
            show_message(f"{OPERATION_NAMES[op]} is not built yet.", True)
    except ValueError as err:
        show_message(str(err), True)
    except Exception as err:
        show_message(f"Error: {err}", True)


tk.Button(root, text="CALCULATE", command=calculate, bg=BTN, fg=TEXT,
          font=("Arial", 13, "bold"), relief="solid", cursor="hand2",
          activebackground=BLUE, width=14).pack(pady=10)

change_size()
root.mainloop()

import tkinter as tk
from tkinter import ttk
from fractions import Fraction

APP_NAME = "MathRix Calculator"
DESCRIPTION = (
    "A matrix calculator that solves addition, subtraction, "
    "multiplication, transpose, inverse, determinants, and scalar."
)
BG, BOX, BTN, BLUE = "#5A97EB", "#DEE8BA", "#E2E1C8", "#3E8BF7"
TEXT, ERR, GRAY = "#2E1A07", "#7B2E2B", "#B3B3B3"
DARK = "#EAE99A"
SIZES = ["1x1", "2x2", "3x3", "4x4"]
ONE_MATRIX = ("transpose", "inverse", "determinant", "scalar")
OPERATION_NAMES = {
    "add": "Addition (A + B)",
    "subtract": "Subtraction (A - B)",
    "multiply": "Multiplication (A x B)",
    "transpose": "Transpose",
    "inverse": "Inverse",
    "determinant": "Determinant",
    "scalar": "Scalar",
}

# ---------- WINDOW ----------
root = tk.Tk()
root.title(APP_NAME)
root.geometry("1000x770")
root.configure(bg=BG)
root.resizable(False, False)

tk.Label(
    root, text=APP_NAME, font=("Bauhaus 93", 40, "bold"), bg=BG, fg=DARK
).pack(pady=(10, 0))
tk.Label(
    root, text=DESCRIPTION, font=("Amasis MT Pro Medium", 14), bg=BG, fg=DARK
).pack()

top_bar = tk.Frame(root, bg=BG)
top_bar.pack(pady=10)
main = tk.Frame(root, bg=BG)
main.pack(pady=5)


def make_box(title_text):
    """Builds one box with a border ."""
    box = tk.Frame(
        main,
        bg=BOX,
        highlightbackground=TEXT,
        highlightthickness=2,
        width=290,
        height=430,
    )
    box.pack_propagate(False)
    box.pack(side="left", padx=10)
    tk.Label(
        box, text=title_text, font=("Arial", 14, "bold"), bg=BOX, fg=TEXT
    ).pack(pady=5)
    return box


box_a, box_b, box_result = (
    make_box("MATRIX A"),
    make_box("MATRIX B"),
    make_box("RESULT"),
)
entries_a, entries_b = [], []
current = {"op": None, "which": None}
op_buttons = []

# SIZE DROPDOWN + NUMBER BOXES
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


# SCALAR (k) BOX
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
            e = tk.Entry(
                grid_frame,
                width=5,
                justify="center",
                font=("Arial", 12),
                disabledbackground=GRAY,
            )
            e.grid(row=r, column=c, padx=3, pady=3)
            entries[r].append(e)


def update_enabled():
    """Grays out the matrix that the chosen operation does not use."""
    one = current["op"] in ONE_MATRIX
    use = {
        "A": not (one and current["which"] == "B"),
        "B": not (one and current["which"] == "A"),
    }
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
result_center = tk.Frame(box_result, bg=BOX)  # keeps the result in the middle
result_center.place(relx=0.5, rely=0.5, anchor="center")  # dead center of the box
result_frame = tk.Frame(result_center, bg=BOX)
result_frame.pack()
steps_label = tk.Label(
    result_center,
    text="",
    font=("Arial", 10),
    bg=BOX,
    fg=TEXT,
    wraplength=260,
    justify="center",
)
steps_label.pack(pady=5)

# "View Full Solution" button (stays hidden until an operation gives a solution)
last_solution = {"text": "", "window": None}
solution_btn = tk.Button(
    result_center,
    text="View Full Solution",
    command=lambda: open_solution(),
    bg=BTN,
    fg=TEXT,
    relief="solid",
    font=("Arial", 9, "bold"),
    cursor="hand2",
    activebackground=BLUE,
)


def show_message(text, error=False, steps=""):
    """Clears the result box and shows a message (error color if error=True)."""
    for w in result_frame.winfo_children():
        w.destroy()
    solution_btn.pack_forget()
    if text:
        tk.Label(
            result_frame,
            text=text,
            font=("Arial", 13, "bold"),
            bg=BOX,
            fg=ERR,  # same color for answers and error messages
            wraplength=250,
        ).pack(pady=(0, 10) if steps else 0)
    steps_label.config(text=steps)
    if steps:
        steps_label.pack(pady=5)
    else:
        steps_label.pack_forget()  # an empty label would push the message up


def show_result(text, note="", solution=""):
    """Shows an answer in the RESULT box. Can be used by ANY operation.
    text = the answer, note = small line under it, solution = full step-by-step
    text. The View Full Solution button only appears if a solution is given."""
    show_message(text, steps=note)
    last_solution["text"] = solution
    if solution:
        solution_btn.pack(pady=(5, 0))


# ---------- FULL SOLUTION WINDOW (shared by all operations) ----------
def open_solution():
    """Opens a pop-up window with the full step-by-step solution of the current answer."""
    old = last_solution["window"]
    if old is not None and old.winfo_exists():
        old.destroy()
    win = tk.Toplevel(root)
    last_solution["window"] = win
    win.title(f"{APP_NAME} - Full Solution")
    win.geometry("720x600")
    win.configure(bg=BG)
    win.transient(root)

    tk.Label(
        win, text="FULL SOLUTION", font=("Arial", 14, "bold"), bg=BG, fg=DARK
    ).pack(pady=(10, 5))

    box = tk.Frame(
        win, bg=BOX, highlightbackground=TEXT, highlightthickness=2
    )
    box.pack(fill="both", expand=True, padx=15, pady=5)
    y_scroll = tk.Scrollbar(box, orient="vertical")
    x_scroll = tk.Scrollbar(box, orient="horizontal")
    text = tk.Text(
        box,
        font=("Courier New", 11),
        bg=BOX,
        fg=TEXT,
        wrap="none",
        relief="flat",
        padx=10,
        pady=10,
        yscrollcommand=y_scroll.set,
        xscrollcommand=x_scroll.set,
    )
    y_scroll.config(command=text.yview)
    x_scroll.config(command=text.xview)
    y_scroll.pack(side="right", fill="y")
    x_scroll.pack(side="bottom", fill="x")
    text.pack(side="left", fill="both", expand=True)
    text.insert("1.0", last_solution["text"])
    # Bold every line that starts with "Answer:" (works for any operation)
    text.tag_configure("answer", font=("Courier New", 11, "bold"))
    for number, line in enumerate(last_solution["text"].split("\n"), start=1):
        if line.startswith("Answer:"):
            text.tag_add("answer", f"{number}.0", f"{number}.end")
    text.config(state="disabled")

    tk.Button(
        win,
        text="CLOSE",
        command=win.destroy,
        bg=BTN,
        fg=TEXT,
        font=("Arial", 13, "bold"),
        relief="solid",
        cursor="hand2",
        activebackground=BLUE,
        width=14,
    ).pack(pady=10)


def check_inputs(entries):
    """Makes sure every box is filled with a valid number. Shows a friendly error if not."""
    for row in entries:
        for e in row:
            text = e.get().strip()
            if text == "":
                raise ValueError("Please fill in all the fields before calculating.")
            try:
                Fraction(text)
            except (ValueError, ZeroDivisionError):
                raise ValueError("Oops! Number lang po ")


# ---------- SHARED HELPERS (usable by every operation) ----------
def read_matrix(entries):
    """Reads the Entry boxes and returns the matrix as a list of lists of Fractions."""
    return [[Fraction(e.get().strip()) for e in row] for row in entries]


def get_minor(matrix, row, col):
    """Returns the smaller matrix left after removing one row and one column."""
    return [
        [value for c, value in enumerate(line) if c != col]
        for r, line in enumerate(matrix)
        if r != row
    ]


def format_number(value):
    """Turns a Fraction into clean text (whole number, or fraction with decimal)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator} ≈ {float(value):.4f}"


def fmt(value):
    """Short text for a Fraction used inside the solution (5 or 1/2)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def term(value):
    """Same as fmt, but puts negative numbers in parentheses."""
    return f"({fmt(value)})" if value < 0 else fmt(value)


def matrix_rows(matrix, pad):
    """Returns the lines that draw a matrix, with the columns lined up."""
    width = max(len(fmt(v)) for row in matrix for v in row)
    return [
        pad + "| " + "  ".join(fmt(v).rjust(width) for v in row) + " |"
        for row in matrix
    ]


# ---------- DETERMINANT CALCULATIONS ----------
def determinant(matrix):
    """Finds the determinant of a 1x1 up to 4x4 matrix.
    1x1 -> the only value, 2x2 -> ad - bc,
    3x3 and 4x4 -> cofactor expansion along the first row."""
    n = len(matrix)
    if n == 1:
        return matrix[0][0]
    if n == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    total = Fraction(0)
    for col in range(n):
        sign = 1 if col % 2 == 0 else -1
        total += sign * matrix[0][col] * determinant(get_minor(matrix, 0, col))
    return total


def solve_steps(matrix, name, depth=0):
    """Solves a determinant step by step. Returns (list of lines, value).
    2x2 uses ad - bc; 3x3 and 4x4 expand along row 1 and solve each minor."""
    n = len(matrix)
    pad = "    " * depth
    eq = " " * len(name)
    if n == 1:
        value = matrix[0][0]
        return [f"{pad}{name} = {fmt(value)}"], value
    if n == 2:
        (a, b), (c, d) = matrix
        value = a * d - b * c
        return [
            f"{pad}{name} = ({fmt(a)})({fmt(d)}) - ({fmt(b)})({fmt(c)})",
            f"{pad}{eq} = {fmt(a * d)} - {term(b * c)}",
            f"{pad}{eq} = {fmt(value)}",
        ], value

    # 3x3 and 4x4: cofactor expansion along the first row
    prefix = "M" if depth == 0 else name + "."
    lines = [f"{pad}Expand along row 1 (signs + - + ...):"]
    minor_lines, minor_values = [], []
    for col in range(n):
        minor = get_minor(matrix, 0, col)
        sub_name = f"{prefix}{col + 1}"
        sub_lines, sub_value = solve_steps(minor, sub_name, depth + 1)
        minor_lines += [f"{pad}{sub_name}: remove row 1, column {col + 1}"]
        minor_lines += matrix_rows(minor, pad + "    ")
        minor_lines += sub_lines + [""]
        minor_values.append((f"{prefix}{col + 1}", sub_value))

    symbols = ""
    products = []
    for col, (sub_name, sub_value) in enumerate(minor_values):
        sign = 1 if col % 2 == 0 else -1
        a = matrix[0][col]
        piece = f"{term(a)}({sub_name})"
        if col == 0:
            symbols += piece
        else:
            symbols += f" {'+' if sign == 1 else '-'} {piece}"
        products.append(sign * a * sub_value)
    value = sum(products, Fraction(0))

    lines.append(f"{pad}{name} = {symbols}")
    lines.append("")
    lines += minor_lines
    lines.append(f"{pad}Put the minors back in:")
    lines.append(f"{pad}{name} = " + " + ".join(term(p) for p in products))
    lines.append(f"{pad}{eq} = {fmt(value)}")
    return lines, value


def build_solution(matrix, name):
    """Builds the whole solution text shown in the Full Solution window."""
    n = len(matrix)
    lines = [f"Matrix {name} ({n}x{n}):"] + matrix_rows(matrix, "") + [""]
    steps, value = solve_steps(matrix, f"det({name})")
    lines += steps
    lines += ["", f"Answer: det({name}) = {fmt(value)}"]
    if value == 0:
        lines.append("The determinant is 0, so the matrix is singular (no inverse).")
    return "\n".join(lines)


def show_determinant(entries, name):
    """Calculates the determinant of the chosen matrix and shows it in the RESULT box."""
    matrix = read_matrix(entries)
    n = len(matrix)
    value = determinant(matrix)
    note = f"Determinant of Matrix {name} ({n}x{n})"
    if value == 0:
        note += "\nThe determinant is 0, so the matrix is singular (no inverse)."
    show_result(
        f"det({name}) = {format_number(value)}", note, build_solution(matrix, name)
    )


# ---------- OPERATION BUTTONS ----------
def update_n_boxes():
    """Shows the scalar box on the left side of the grid only for Scalar."""
    for name, frame, grid in (
        ("A", n_frame_a, grid_a),
        ("B", n_frame_b, grid_b),
    ):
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
    btn = tk.Button(
        parent,
        text=text,
        bg=BTN,
        fg=TEXT,
        relief="solid",
        font=("Arial", 9, "bold"),
        cursor="hand2",
        activebackground=BLUE,
    )
    btn.config(command=lambda: select_op(op, which, btn))
    btn.pack(side="left", padx=3, pady=3)
    op_buttons.append(btn)


# Top bar: operations that need BOTH matrices
for label, op in (
    ("Addition", "add"),
    ("Subtraction", "subtract"),
    ("Multiplication", "multiply"),
):
    make_op_button(top_bar, label, op, None)

# Operations that need ONE matrix
for box, which in ((box_a, "A"), (box_b, "B")):
    frame = tk.Frame(box, bg=BOX)
    frame.pack(side="bottom", pady=10)
    for label in ("Transpose", "Inverse", "Determinant", "Scalar"):
        make_op_button(frame, label, label.lower(), which)


# CALCULATE (checks inputs, then runs the chosen operation)
def calculate():
    op, name = current["op"], current["which"]
    if op is None:
        show_message("Please choose an operation first!", True)
        return
    try:
        if op in ONE_MATRIX:
            if op == "scalar":
                check_inputs([[n_a if name == "A" else n_b]])
            check_inputs(entries_a if name == "A" else entries_b)
            chosen = f"{OPERATION_NAMES[op]} of Matrix {name}"
            if op == "determinant":
                show_determinant(entries_a if name == "A" else entries_b, name)
            # Other operations: add their branch here, then call
            # show_result(answer_text, note, full_solution_text)
        else:
            check_inputs(entries_a)
            check_inputs(entries_b)
            chosen = OPERATION_NAMES[op]
    except ValueError as err:
        show_message(str(err), True)


# CLEAR FIELDS (empties the number boxes and the RESULT box)
def clear_fields():
    """Erases every number box, the scalar boxes, and the result."""
    for entries in (entries_a, entries_b):
        for row in entries:
            for e in row:
                e.config(state="normal")  # a grayed-out box can't be erased
                e.delete(0, "end")
    n_a.delete(0, "end")
    n_b.delete(0, "end")
    update_enabled()  # gray out the unused matrix again
    show_message("")


action_bar = tk.Frame(root, bg=BG)
action_bar.pack(pady=10)
tk.Button(
    action_bar,
    text="CALCULATE",
    command=calculate,
    bg=BTN,
    fg=TEXT,
    font=("Arial", 13, "bold"),
    relief="solid",
    cursor="hand2",
    activebackground=BLUE,
    width=14,
).pack(side="left", padx=5)
tk.Button(
    action_bar,
    text="CLEAR",
    command=clear_fields,
    bg=BTN,
    fg=TEXT,
    font=("Arial", 13, "bold"),
    relief="solid",
    cursor="hand2",
    activebackground=BLUE,
    width=14,
).pack(side="left", padx=5)

change_size()
root.mainloop()

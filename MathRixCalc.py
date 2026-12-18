import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont
from fractions import Fraction


APP_NAME = "MathRix Calculator"
DESCRIPTION = ("A matrix calculator that solves addition, subtraction, "
               "multiplication, transpose, inverse,  determinants, and scalar.")
BG, BOX, BTN, BLUE = "#5A97EB", "#DEE8BA", "#E2E1C8", "#3E8BF7"
TEXT, ERR, GRAY = "#2E1A07", "#000000", "#B3B3B3"
DARK = "#EAE99A"
SIZES = ["1x1", "2x2", "3x3", "4x4"]
ONE_MATRIX = ("transpose", "inverse", "determinant", "scalar")
OPERATION_NAMES = {"add": "Addition (A + B)", "subtract": "Subtraction (A - B)",
                   "multiply": "Multiplication (A x B)", "transpose": "Transpose",
                   "inverse": "Inverse", "determinant": "Determinant", "scalar": "Scalar"}

# Validation messages (kept in one place so the wording is easy to change)
MSG_INVALID = "Oops! Please enter valid numbers only po."
MSG_EMPTY = "Oops! Please fill in all required fields first po."
MSG_NO_OP = "Oops! Please select an operation po before calculating."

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
last_solution = {"text": "", "window": None}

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


def reset_solution():
    """Forgets the old solution and closes its window so nothing stale is left."""
    old = last_solution["window"]
    if old is not None and old.winfo_exists():
        old.destroy()
    last_solution["window"] = None
    last_solution["text"] = ""
    solution_btn.pack_forget()


def show_message(text, error=False, steps=""):
    """Clears the result box and shows a message (error color if error=True)."""
    for w in result_frame.winfo_children():
        w.destroy()
    reset_solution()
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


# ---------- ERROR DISPLAY (icon + text) ----------
ERROR_FONT = ("Arial", 13, "bold")  # same font the error text always used


def icon_pixels(size, scale=4):
    """Returns the icon as a list of rows of '#rrggbb' colors (black circle, white X).
    Tkinter's Canvas has no anti-aliasing, so the icon is drawn pixel by pixel:
    every pixel is sampled scale x scale times and the samples are averaged,
    which makes the circle edge (and the X) smooth. Every shape is measured from
    the exact center (size / 2, size / 2), so the X is centered both ways."""
    half = size / 2
    arm = size * 0.20       # how far each arm of the X reaches from the center
    stroke = size * 0.075   # half of the thickness of the X lines
    root2 = 2 ** 0.5
    bg = tuple(int(BOX[i:i + 2], 16) for i in (1, 3, 5))

    def sample(dx, dy):
        """Color of one tiny sample point, given its offset from the center."""
        if dx * dx + dy * dy > half * half:
            return bg                                   # outside the circle
        for ux, uy in ((1, 1), (1, -1)):                # the two diagonals of the X
            t = (dx * ux + dy * uy) / root2             # position along the diagonal
            t = max(-arm * root2, min(arm * root2, t))  # clamp to the arm length
            px, py = dx - t * ux / root2, dy - t * uy / root2
            if px * px + py * py <= stroke * stroke:
                return (255, 255, 255)                  # on the X
        return (0, 0, 0)                                # black circle

    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            total = [0, 0, 0]
            for j in range(scale):
                for i in range(scale):
                    color = sample(x + (i + 0.5) / scale - half,
                                   y + (j + 0.5) / scale - half)
                    for k in range(3):
                        total[k] += color[k]
            count = scale * scale
            row.append("#%02x%02x%02x" % tuple(round(v / count) for v in total))
        rows.append(row)
    return rows


def make_error_icon(parent, size):
    """Creates the error icon as a Label showing a smooth, centered image."""
    img = tk.PhotoImage(master=parent, width=size, height=size)
    for y, row in enumerate(icon_pixels(size)):
        img.put("{" + " ".join(row) + "}", to=(0, y))
    icon = tk.Label(parent, image=img, bg=BOX, bd=0, highlightthickness=0)
    icon.image = img  # keep a reference so Tkinter does not delete the image
    return icon


def show_errors(messages):
    """Shows one or more error messages in the RESULT box.
    Every message gets its own row: a black circle icon on the left and the
    error text on the right, on the same line. The icon is sized from the
    text's line height so it always matches the font, and the whole group
    is centered in the box because result_center is already centered."""
    for w in result_frame.winfo_children():
        w.destroy()
    reset_solution()
    steps_label.config(text="")
    steps_label.pack_forget()

    line_height = tkfont.Font(family=ERROR_FONT[0], size=ERROR_FONT[1],
                              weight=ERROR_FONT[2]).metrics("linespace")
    icon_size = max(14, int(line_height * 0.85))  # proportional to the text

    for message in messages:
        row = tk.Frame(result_frame, bg=BOX)
        row.pack(anchor="w", pady=5)  # same spacing between every error row
        text_label = tk.Label(row, text=message, font=ERROR_FONT, bg=BOX, fg=ERR,
                              wraplength=230, justify="left")
        text_label.grid(row=0, column=1)
        # If the text height and icon height differ by an odd number of pixels the
        # icon would sit half a pixel off-center, so nudge the icon by 1px to match.
        size = icon_size + ((text_label.winfo_reqheight() - icon_size) % 2)
        icon = make_error_icon(row, size)
        icon.grid(row=0, column=0, padx=(0, 8))  # grid centers it vertically


def show_result(text, note="", solution=""):
    """Shows an answer in the RESULT box. Can be used by ANY operation.
    text = the answer, note = small line under it, solution = full step-by-step
    text. The View Full Solution button only appears if a solution is given."""
    show_message(text, steps=note)
    last_solution["text"] = solution
    if solution:
        solution_btn.config(state="normal")
        solution_btn.pack(pady=(5, 0))


def display_matrix(matrix, steps=""):
    """Renders a result matrix inside result_frame (sized to fit any 1x1 - 4x4)."""
    for w in result_frame.winfo_children():
        w.destroy()
    reset_solution()
    texts = [[fmt(v) for v in row] for row in matrix]

    def fit(texts):
        """Finds the biggest font where the whole matrix fits inside the RESULT box."""
        width = max(4, max(len(t) for row in texts for t in row) + 1)
        for size in (12, 11, 10, 9, 8, 7):
            pad = 4 if size >= 11 else 2
            zero = tkfont.Font(family="Arial", size=size, weight="bold").measure("0")
            if len(texts[0]) * (width * zero + 2 * pad + 8) <= 270:
                return width, size, pad
        return None

    shape = fit(texts)
    if shape is None:  # numbers too long: show decimals here (exact values are in the solution)
        texts = [[f"{float(v):.4f}".rstrip("0").rstrip(".") for v in row] for row in matrix]
        shape = fit(texts) or (max(len(t) for row in texts for t in row) + 1, 7, 2)
        steps = (steps + "\n" if steps else "") + "(decimals shown - see Full Solution for exact values)"
    width, size, pad = shape
    grid = tk.Frame(result_frame, bg=BOX)
    grid.pack(pady=15)
    for r, row in enumerate(texts):
        for c, label_text in enumerate(row):
            tk.Label(grid, text=label_text, width=width,
                     font=("Arial", size, "bold"),
                     bg=BTN, fg=ERR, relief="solid", bd=1).grid(
                row=r, column=c, padx=pad, pady=pad, ipady=4
            )
    steps_label.config(text=steps)
    steps_label.pack_forget()
    if steps:
        steps_label.pack(pady=5)


def show_matrix_result(matrix, note, solution):
    """Shows a matrix answer + its note, and enables the Full Solution button."""
    display_matrix(matrix, note)
    last_solution["text"] = solution
    solution_btn.config(state="normal")
    solution_btn.pack(pady=(5, 0))


# ------SOLUTION-------
def open_solution():
    """Opens a pop-up window with the full step-by-step solution of the current answer."""
    if not last_solution["text"]:
        return
    old = last_solution["window"]
    if old is not None and old.winfo_exists():
        old.destroy()
    win = tk.Toplevel(root)
    last_solution["window"] = win
    win.title(f"{APP_NAME} - Full Solution")
    win.geometry("720x600")
    win.minsize(420, 300)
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

    # Same look for every operation: bold title and section labels, and the
    # ONE final answer (everything after "Answer:") in the answer color.
    text.tag_configure("heading", font=("Courier New", 11, "bold"))
    text.tag_configure("answer", font=("Courier New", 11, "bold"), foreground=ERR)
    lines = last_solution["text"].split("\n")
    answer_seen = False
    for number, line in enumerate(lines, start=1):
        if answer_seen:
            text.tag_add("answer", f"{number}.0", f"{number}.end")
        if number == 1 or line in ("Given:", "Solution:", "Answer:"):
            text.tag_add("heading", f"{number}.0", f"{number}.end")
        if line == "Answer:":
            answer_seen = True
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


# ---------- INPUT VALIDATION ----------
class InputErrors(Exception):
    """Raised by validate_inputs. `messages` holds every error found (not just the first)."""

    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def validate_inputs(grids, operation_selected=True):
    """Checks EVERY required field before any math is done.
    grids = list of grids; each grid is a list of rows of Entry boxes
    (the scalar box is passed as [[entry]]).
    The conditions are checked independently, in one pass over all fields:
    - Empty boxes set the 'empty' flag.
    - Boxes that are not valid numbers set the 'invalid' flag.
      (Empty boxes are never counted as invalid.)
    Both flags can be on at once, so both messages can be shown together.
    The 'select an operation' error is only added when the inputs themselves
    are complete and valid, so it never hides a real input problem.
    When NO operation is selected yet, we don't know which matrices will be needed,
    so ONE completely filled matrix is enough to count as "inputs provided"
    (a half-filled matrix, or nothing filled at all, still counts as empty).
    Returns one matrix of Fractions per grid, or raises InputErrors."""
    has_empty = has_invalid = False
    matrices = []
    fill_counts = []  # (empty boxes, total boxes) for each grid
    for entries in grids:
        matrix = []
        empties = total = 0
        for row in entries:
            parsed_row = []
            for e in row:
                total += 1
                text = e.get().strip()
                if text == "":
                    has_empty = True
                    empties += 1
                    parsed_row.append(None)
                    continue
                try:
                    parsed_row.append(Fraction(text))
                except (ValueError, ZeroDivisionError):
                    has_invalid = True
                    parsed_row.append(None)
            matrix.append(parsed_row)
        matrices.append(matrix)
        fill_counts.append((empties, total))

    if not operation_selected:
        one_complete = any(empties == 0 for empties, total in fill_counts)
        half_filled = any(0 < empties < total for empties, total in fill_counts)
        has_empty = half_filled or not one_complete

    errors = []
    if has_empty:
        errors.append(MSG_EMPTY)
    if has_invalid:
        errors.append(MSG_INVALID)
    if not errors and not operation_selected:
        errors.append(MSG_NO_OP)  # inputs are fine, so the only problem is the operation
    if errors:
        raise InputErrors(errors)
    return matrices


# ======================================================================
#                  MATH  (no GUI code below this line
#                  until the "SHOW FUNCTIONS" section)
# ======================================================================

# ---------- SHARED HELPERS ----------
def fmt(value):
    """Short text for a Fraction used inside the solution (5 or 1/2)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def term(value):
    """Same as fmt, but puts negative numbers in parentheses."""
    return f"({fmt(value)})" if value < 0 else fmt(value)


def format_number(value):
    """Turns a Fraction into clean text (whole number, or fraction with decimal)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator} ≈ {float(value):.4f}"


def matrix_rows(matrix, pad):
    """Returns the lines that draw a matrix, with the columns lined up."""
    width = max(len(fmt(v)) for row in matrix for v in row)
    return [
        pad + "| " + "  ".join(fmt(v).rjust(width) for v in row) + " |"
        for row in matrix
    ]


def labeled_matrix(name, matrix):
    """Draws a matrix with its name on the first row:  A = | 1  2 |"""
    prefix = f"{name} = "
    rows = matrix_rows(matrix, "")
    return [(prefix if i == 0 else " " * len(prefix)) + row
            for i, row in enumerate(rows)]


def build_solution(title, given, steps, answer):
    """Builds the ONE solution layout used by every operation:
    title, Given, Solution (steps), then a single Answer label at the end."""
    def indent(lines):
        return [("  " + line) if line else "" for line in lines]
    lines = [title, "", "Given:"] + indent(given)
    lines += ["", "Solution:"] + indent(steps)
    lines += ["", "Answer:"] + indent(answer)
    return "\n".join(lines)


def get_minor(matrix, row, col):
    """Returns the smaller matrix left after removing one row and one column."""
    return [
        [value for c, value in enumerate(line) if c != col]
        for r, line in enumerate(matrix)
        if r != row
    ]


# ---------- ADDITION ----------
def add(x, y):
    """Adds matrix x and matrix y (entry by entry)."""
    if len(x) != len(y) or len(x[0]) != len(y[0]):
        raise ValueError("Matrices must be the same size to add!")
    return [[x[i][j] + y[i][j] for j in range(len(x[0]))] for i in range(len(x))]


# ---------- SUBTRACTION ----------
def subtract(x, y):
    """Subtracts matrix y from matrix x (entry by entry)."""
    if len(x) != len(y) or len(x[0]) != len(y[0]):
        raise ValueError("Matrices must be the same size to subtract!")
    return [[x[i][j] - y[i][j] for j in range(len(x[0]))] for i in range(len(x))]


def build_add_sub_solution(a, b, result, op):
    """Builds the solution text for A + B or A - B (shared by Addition and Subtraction)."""
    sign = "+" if op == "add" else "-"
    word = "Add" if op == "add" else "Subtract"
    given = labeled_matrix("A", a) + [""] + labeled_matrix("B", b)
    steps = [f"Let C = A {sign} B. {word} the entries in the same position:", ""]
    for i in range(len(a)):
        for j in range(len(a[0])):
            steps.append(
                f"C[{i+1},{j+1}] = {term(a[i][j])} {sign} {term(b[i][j])}"
                f" = {fmt(result[i][j])}"
            )
    return build_solution(OPERATION_NAMES[op], given, steps,
                          labeled_matrix(f"A {sign} B", result))


# ---------- MULTIPLICATION ----------
def multiply_matrices(a, b):
    """Computes A x B using row-by-column multiplication."""
    if len(a[0]) != len(b):
        raise ValueError("Cannot multiply: columns of A must equal rows of B!")
    return [[sum((a[i][k] * b[k][j] for k in range(len(b))), Fraction(0))
             for j in range(len(b[0]))] for i in range(len(a))]


def build_multiplication_solution(a, b, result):
    """Builds the step-by-step solution text for A x B."""
    given = labeled_matrix("A", a) + [""] + labeled_matrix("B", b)
    steps = ["Let C = A x B. Each entry is (row i of A) times (column j of B):", ""]
    for i in range(len(a)):
        for j in range(len(b[0])):
            ks = range(len(b))
            products = [a[i][k] * b[k][j] for k in ks]
            parts = [f"{term(a[i][k])}*{term(b[k][j])}" for k in ks]
            pieces = [" + ".join(parts), " + ".join(term(p) for p in products)]
            if pieces[-1] != fmt(result[i][j]):
                pieces.append(fmt(result[i][j]))
            if pieces[0] == pieces[1]:
                pieces.pop(1)
            steps.append(f"C[{i+1},{j+1}] = " + " = ".join(pieces))
    return build_solution(OPERATION_NAMES["multiply"], given, steps,
                          labeled_matrix("A x B", result))


# ---------- TRANSPOSE ----------
def transpose(m):
    """Swaps rows and columns."""
    return [list(row) for row in zip(*m)]


def build_transpose_solution(m, result, name):
    """Builds the solution text for the transpose of a matrix."""
    given = labeled_matrix(name, m)
    steps = [f"Row i of {name} becomes column i of {name}^T:", ""]
    for i, row in enumerate(m):
        values = ", ".join(fmt(v) for v in row)
        steps.append(f"Row {i+1} of {name} = [{values}]  ->  Column {i+1} of {name}^T")
    return build_solution(f"Transpose of Matrix {name}", given, steps,
                          labeled_matrix(f"{name}^T", result))


# ---------- DETERMINANT ----------
def determinant(matrix):
    """Finds the determinant of a 1x1 up to 4x4 matrix.
    1x1 -> the only value, 2x2 -> ad - bc,
    3x3 and 4x4 -> cofactor expansion along the first row."""
    n = len(matrix)
    if n != len(matrix[0]):
        raise ValueError("Matrix must be square!")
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
        minor_values.append((sub_name, sub_value))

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


def build_determinant_solution(matrix, name, value, steps):
    """Builds the solution text for the determinant of a matrix."""
    answer = [f"det({name}) = {format_number(value)}"]
    if value == 0:
        answer.append("The determinant is 0, so the matrix is singular (no inverse).")
    return build_solution(f"Determinant of Matrix {name}",
                          labeled_matrix(name, matrix), steps, answer)


# ---------- INVERSE ----------
def augmented_rows(aug, n):
    """Draws the augmented matrix [ left | right ] with the columns lined up."""
    width = max(len(fmt(v)) for row in aug for v in row)
    return ["| " + "  ".join(fmt(v).rjust(width) for v in row[:n])
            + " | " + "  ".join(fmt(v).rjust(width) for v in row[n:]) + " |"
            for row in aug]


def gauss_jordan_steps(matrix, name):
    """Row-reduces [A | I] to [I | A^-1] (Gauss-Jordan).
    Returns (list of lines, inverse). The inverse is None if A is singular."""
    n = len(matrix)
    aug = [list(row) + [Fraction(int(i == j)) for j in range(n)]
           for i, row in enumerate(matrix)]
    lines = [f"Start with the augmented matrix [{name} | I]:"]
    lines += augmented_rows(aug, n) + [""]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if pivot is None:
            return lines, None
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
            lines.append(f"Swap R{col+1} and R{pivot+1}:")
            lines += augmented_rows(aug, n) + [""]
        p = aug[col][col]
        if p != 1:
            aug[col] = [v / p for v in aug[col]]
            lines.append(f"R{col+1} = R{col+1} / {term(p)}:")
            lines += augmented_rows(aug, n) + [""]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [x - f * y for x, y in zip(aug[r], aug[col])]
                lines.append(f"R{r+1} = R{r+1} - {term(f)}*R{col+1}:")
                lines += augmented_rows(aug, n) + [""]
    lines.append(f"The left side is now I, so the right side is {name}^-1.")
    return lines, [row[n:] for row in aug]


def inverse(matrix):
    """Returns the inverse of a square matrix, or raises ValueError if it has none."""
    if len(matrix) != len(matrix[0]):
        raise ValueError("Matrix must be square!")
    if determinant(matrix) == 0:
        raise ValueError("Matrix has no inverse! (determinant is 0)")
    return gauss_jordan_steps(matrix, "A")[1]


def build_inverse_solution(matrix, name, det_value):
    """Builds the solution text for the inverse. Returns (solution, inverse or None)."""
    given = labeled_matrix(name, matrix)
    title = f"Inverse of Matrix {name}"
    det_steps, _ = solve_steps(matrix, f"det({name})")
    if det_value == 0:
        steps = ["Check the determinant first:", ""] + det_steps
        steps += ["", f"det({name}) = 0, so the inverse does not exist."]
        answer = [f"Matrix {name} has no inverse because det({name}) = 0.",
                  "The matrix is singular."]
        return build_solution(title, given, steps, answer), None
    gj_lines, inv = gauss_jordan_steps(matrix, name)
    steps = [f"det({name}) = {fmt(det_value)}, which is not 0, so the inverse exists.",
             f"Use Gauss-Jordan: row-reduce [{name} | I] into [I | {name}^-1].", ""]
    steps += gj_lines
    return build_solution(title, given, steps,
                          labeled_matrix(f"{name}^-1", inv)), inv


# ---------- SCALAR MULTIPLICATION ----------
def scalar_multiply(m, n):
    """Multiplies every element in matrix m by scalar n."""
    k = n if isinstance(n, Fraction) else Fraction(str(n).strip())
    return [[k * val for val in row] for row in m]


def build_scalar_solution(m, k, result, name):
    """Builds the solution text for n x matrix."""
    given = [f"n = {fmt(k)}", ""] + labeled_matrix(name, m)
    steps = [f"Multiply every entry of {name} by n = {fmt(k)}:", ""]
    for i in range(len(m)):
        for j in range(len(m[0])):
            steps.append(
                f"n*{name}[{i+1},{j+1}] = {term(k)}*{term(m[i][j])} = {fmt(result[i][j])}"
            )
    return build_solution(f"Scalar Multiplication of Matrix {name}", given, steps,
                          labeled_matrix(f"{fmt(k)} x {name}", result))


# ======================================================================
#                SHOW FUNCTIONS (connect math to the GUI)
# ======================================================================
def show_add_subtract(op, a, b):
    """Calculates A + B or A - B, displays it in RESULT, and prepares the Full Solution."""
    result = add(a, b) if op == "add" else subtract(a, b)
    note = f"{OPERATION_NAMES[op]} ({len(a)}x{len(a[0])})"
    show_matrix_result(result, note, build_add_sub_solution(a, b, result, op))


def show_multiplication(a, b):
    """Calculates A x B, displays it in RESULT, and prepares the Full Solution."""
    result = multiply_matrices(a, b)
    note = f"Multiplication of Matrix A and Matrix B ({len(a)}x{len(a[0])})"
    show_matrix_result(result, note, build_multiplication_solution(a, b, result))


def show_transpose(m, name):
    """Calculates the transpose of the chosen matrix and shows it in RESULT."""
    result = transpose(m)
    note = f"Transpose of Matrix {name} ({len(m)}x{len(m[0])})"
    show_matrix_result(result, note, build_transpose_solution(m, result, name))


def show_determinant(m, name):
    """Calculates the determinant of the chosen matrix and shows it in RESULT."""
    steps, value = solve_steps(m, f"det({name})")
    note = f"Determinant of Matrix {name} ({len(m)}x{len(m)})"
    if value == 0:
        note += "\nThe determinant is 0, so the matrix is singular (no inverse)."
    show_result(f"det({name}) = {format_number(value)}", note,
                build_determinant_solution(m, name, value, steps))


def show_inverse(m, name):
    """Calculates the inverse of the chosen matrix and shows it in RESULT."""
    det_value = determinant(m)  # also checks the matrix is square
    solution, inv = build_inverse_solution(m, name, det_value)
    if inv is None:
        show_result("No inverse exists",
                    f"Matrix {name} is singular: det({name}) = 0, so it has no inverse.",
                    solution)
    else:
        show_matrix_result(inv, f"Inverse of Matrix {name} ({len(m)}x{len(m)})", solution)


def show_scalar(m, k, name):
    """Calculates n x matrix for the chosen matrix and shows it in RESULT."""
    result = scalar_multiply(m, k)
    note = f"Scalar Multiplication of Matrix {name} by n = {fmt(k)}"
    show_matrix_result(result, note, build_scalar_solution(m, k, result, name))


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
    show_message("")  # remove the old answer so it never matches the new operation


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
    for label in ("Transpose", "Inverse", "Determinant", "Scalar"):
        make_op_button(frame, label, label.lower(), which)


#  CALCULATE
def calculate():
    """Validates ONLY the fields the chosen operation needs, then runs the math.
    Any error (validation or math) is shown in the RESULT box with icons."""
    op, name = current["op"], current["which"]
    try:
        # 1. Decide which fields are required. With no operation selected yet,
        #    both matrices are enabled, so both are checked.
        if op in ONE_MATRIX:
            grids = [entries_a if name == "A" else entries_b]  # the one active matrix
            if op == "scalar":
                grids.append([[n_a if name == "A" else n_b]])  # plus its n box
        else:
            grids = [entries_a, entries_b]
        # 2. Validate ALL required fields first. This raises InputErrors holding
        #    every error found. "Select an operation" is only added when the
        #    inputs are complete and valid but no operation is chosen.
        parsed = validate_inputs(grids, operation_selected=op is not None)
        # 3. Inputs are fine and an operation is selected, so do the math.
        if op in ONE_MATRIX:
            m = parsed[0]
            if op == "transpose":
                show_transpose(m, name)
            elif op == "inverse":
                show_inverse(m, name)
            elif op == "determinant":
                show_determinant(m, name)
            else:
                show_scalar(m, parsed[1][0][0], name)
        else:
            a, b = parsed  # both matrices were validated above
            if op in ("add", "subtract"):
                show_add_subtract(op, a, b)
            else:
                show_multiplication(a, b)
    except InputErrors as err:
        show_errors(err.messages)  # one icon row per error
    except ValueError as err:
        show_errors([str(err)])  # math errors (e.g. not a square matrix)
    except Exception as err:
        show_errors([f"Error: {err}"])


# CLEAR FIELDS (empties the number boxes and the RESULT box)
def clear_fields():
    """Resets the calculator to how it looks when the program first opens:
    no operation selected, 2x2 empty matrices (both enabled), scalar boxes
    hidden and empty, and nothing in the RESULT box (no answer, solution or error)."""
    current["op"], current["which"] = None, None  # forget the selected operation
    for b in op_buttons:
        b.config(bg=BTN)                          # all operation buttons look unselected
    n_a.delete(0, "end")                          # empty the scalar boxes...
    n_b.delete(0, "end")
    update_n_boxes()                              # ...and hide them again
    size_a.set("2x2")                             # back to the starting size
    # change_size redraws brand-new empty grids (this erases every value, even in
    # grayed-out boxes), re-enables them for "no operation" and clears the RESULT box
    # (which also closes any open Full Solution window).
    change_size()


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

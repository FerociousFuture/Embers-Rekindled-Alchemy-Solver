import tkinter as tk
from tkinter import ttk, messagebox
from itertools import product
from typing import List, Dict, Any, Tuple

# --- Base Configuration (5 items) ---
ALL_ITEMS: Dict[str, str] = {
    'L': 'Lead',
    'D': 'Dawstone',
    'C': 'Copper',
    'I': 'Iron',
    'S': 'Silver'
}
# COLORS
COLOR_MAP_ALL: Dict[str, str] = {
    'Lead': '#CE93D8',      # Light Purple
    'Dawstone': '#FFEB3B',  # Yellow
    'Copper': '#FF7043',    # Orange
    'Iron': '#607D8B',      # Blue Gray
    'Silver': '#FFFFFF'     # White
}
# UI Colors
BG_DARK = '#212121' 
BG_MEDIUM = '#424242' 
TEXT_LIGHT = '#FFFFFF' 
BORDER_COLOR = '#616161' 

# Global configuration variables
GLOBAL_ITEMS: List[str] = []
GLOBAL_LENGTH: int = 0

# State and UI variables
remaining_possibilities: List[List[str]] = []
attempts_made: List[Tuple[List[str], Tuple[int, int]]] = []
suggestion_canvas: Any = None
attempt_comboboxes: List[ttk.Combobox] = [] 
status_label: Any = None
log_text: Any = None
orange_spinbox: Any = None
gray_spinbox: Any = None
root: Any = None
config_root: Any = None

# --- Solving Logic ---

# - Hints -

def evaluate_attempt(secret: List[str], attempt: List[str]) -> Tuple[int, int]:
    """Calculates the hints."""
    n = len(secret)
    oranges = 0
    marked_secret = [False] * n
    marked_attempt = [False] * n
    
    # 1. Count Oranges
    for i in range(n):
        if attempt[i] == secret[i]:
            oranges += 1
            marked_secret[i] = True
            marked_attempt[i] = True
            
    # 2. Count Grays
    grays = 0
    for i in range(n):
        if not marked_attempt[i]: 
            for j in range(n):
                if not marked_secret[j] and attempt[i] == secret[j]:
                    grays += 1
                    marked_secret[j] = True 
                    break 
                        
    return (oranges, grays)

def generate_combinations(items: List[str], length: int) -> List[List[str]]:
    """Generates all possible combinations."""
    return [list(c) for c in product(items, repeat=length)]

# --- Interface Functions ---

def start_game():
    """Initializes the game and clears the interface."""
    global remaining_possibilities, attempts_made
        
    remaining_possibilities = generate_combinations(GLOBAL_ITEMS, GLOBAL_LENGTH)
    attempts_made = []
    
    for cb in attempt_comboboxes:
        cb.set('')
        
    orange_spinbox.delete(0, tk.END)
    orange_spinbox.insert(0, 0)
    gray_spinbox.delete(0, tk.END)
    gray_spinbox.insert(0, 0)
    
    log_text.delete(1.0, tk.END)
    
    update_status()

def update_status():
    """Updates the status display and suggestion."""
    global suggestion_canvas
    
    num_remaining = len(remaining_possibilities)
    total_possible = len(GLOBAL_ITEMS) ** GLOBAL_LENGTH
    
    if num_remaining == 1:
        solution_found = remaining_possibilities[0]
        result = f"SOLUTION FOUND! The code is:\n{' '.join(solution_found)}"
        messagebox.showinfo("Success", result)
        status_label.config(text=f"Attempts made: {len(attempts_made)} of {num_remaining} (Initial total: {total_possible})", fg='lime')
        draw_suggestion(solution_found, suggestion_canvas)
        return

    if num_remaining == 0:
        status_label.config(text="ERROR: No possibilities remain. Check your hints.", fg='red')
        draw_suggestion([], suggestion_canvas)
        return

    next_attempt = remaining_possibilities[0]
    
    status_label.config(text=f"Attempts made: {len(attempts_made)} of {num_remaining} (Initial total: {total_possible})", fg=TEXT_LIGHT)
    
    draw_suggestion(next_attempt, suggestion_canvas)
    
    log_text.delete(1.0, tk.END)
    for i, (attempt, hints) in enumerate(attempts_made):
        log_text.insert(tk.END, f"Attempt {i+1}: {' '.join(attempt)} -> {hints[0]} O, {hints[1]} G\n")


def draw_suggestion(suggestion_list: List[str], canvas_widget: Any):
    """Draws colored circles for the suggestion on the canvas."""
    canvas_widget.delete("all")
    if not suggestion_list:
        return

    circle_size = 25 
    padding = 5 
    
    canvas_width = canvas_widget.winfo_width()
    if canvas_width < 1: 
        canvas_width = 450
    
    total_circles_width = GLOBAL_LENGTH * circle_size + (GLOBAL_LENGTH - 1) * padding
    start_x = (canvas_width - total_circles_width) / 2
    if start_x < 0: start_x = 5 

    for i, item_name in enumerate(suggestion_list):
        color = COLOR_MAP_ALL.get(item_name, 'gray')
        x1 = start_x + i * (circle_size + padding)
        y1 = 5 
        x2 = x1 + circle_size
        y2 = y1 + circle_size
        canvas_widget.create_oval(x1, y1, x2, y2, fill=color, outline='black', width=2)
        
        item_abbrev = [k for k, v in ALL_ITEMS.items() if v == item_name][0]
        canvas_widget.create_text(x1 + circle_size/2, y1 + circle_size/2, text=item_abbrev, fill='black', font=('Arial', 9, 'bold'))


def process_attempt():
    """Collects input data, applies filter and updates the interface."""
    global remaining_possibilities
    
    # 1. Collect and validate the attempt
    attempt_list_names = []
    for i, cb in enumerate(attempt_comboboxes):
        selected_item = cb.get()
        if not selected_item:
            messagebox.showerror("Input Error", f"Select an item for position {i+1}.")
            return
        attempt_list_names.append(selected_item)

    # 2. Collect and validate the hints
    try:
        oranges = int(orange_spinbox.get())
        grays = int(gray_spinbox.get())
        if not (0 <= oranges + grays <= GLOBAL_LENGTH and oranges >= 0 and grays >= 0):
            messagebox.showerror("Hint Error", f"Invalid hints. The sum cannot exceed {GLOBAL_LENGTH}.")
            return
    except ValueError:
        messagebox.showerror("Input Error", "Hints must be integer numbers.")
        return
    
    hints_obtained = (oranges, grays)
    
    # 3. Apply the filter
    if oranges == GLOBAL_LENGTH:
        messagebox.showinfo("Winner", f"Code solved: {' '.join(attempt_list_names)}")
        start_game()
        return

    new_possible_list = []
    
    for possible_code in remaining_possibilities:
        hypothetical_hints = evaluate_attempt(possible_code, attempt_list_names)
        
        if hypothetical_hints == hints_obtained:
            new_possible_list.append(possible_code)
            
    remaining_possibilities = new_possible_list
    attempts_made.append((attempt_list_names, hints_obtained))
    
    # 4. Clear and update
    for cb in attempt_comboboxes:
        cb.set('')
    orange_spinbox.delete(0, tk.END)
    orange_spinbox.insert(0, 0)
    gray_spinbox.delete(0, tk.END)
    gray_spinbox.insert(0, 0)
    
    update_status()

# --- Transition Functions ---

def return_to_config():
    """Destroys the main window and returns to configuration."""
    global root
    if root:
        root.destroy()
    configure_interface()

# --- Configuration Window ---

def launch_solver():
    """Takes configuration from the window and launches the main interface."""
    global GLOBAL_LENGTH, GLOBAL_ITEMS, config_root
    
    # 1. Get length
    try:
        length = int(length_entry.get())
        if not (2 <= length <= 6):
            messagebox.showerror("Error", "Length must be a number between 2 and 6.")
            return
        GLOBAL_LENGTH = length
    except ValueError:
        messagebox.showerror("Error", "Enter a valid length (integer number).")
        return
        
    # 2. Get selected items
    selected_items = [var.get() for var in item_vars if var.get() != '0']
    
    if len(selected_items) < 2:
        messagebox.showerror("Error", "Select at least 2 items.")
        return
    
    GLOBAL_ITEMS = selected_items
    
    # 3. Close configuration window
    config_root.destroy()
    
    # 4. Start the main window
    launch_main_window()

def configure_interface():
    """Creates and displays the initial configuration window."""
    global config_root, length_entry, item_vars
    
    config_root = tk.Tk()
    config_root.title("Mastermind Configuration")
    config_root.geometry("400x450")
    config_root.resizable(False, False)
    config_root.configure(bg=BG_DARK)
    
    main_frame = tk.Frame(config_root, padx=20, pady=20, bg=BG_MEDIUM, bd=2, relief=tk.RAISED)
    main_frame.pack(pady=20, padx=20)
    
    # --- Length Configuration ---
    tk.Label(main_frame, text="1. Positions in the code:", font=('Arial', 11, 'bold'), bg=BG_MEDIUM, fg=TEXT_LIGHT).pack(pady=5)
    length_entry = tk.Entry(main_frame, width=5, font=('Arial', 10), justify='center', bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    length_entry.insert(0, '6') 
    length_entry.pack()
    tk.Label(main_frame, text="(Range: 2 to 6)", font=('Arial', 9), bg=BG_MEDIUM, fg='#BDBDBD').pack()
    
    # --- Item selection ---
    tk.Label(main_frame, text="\n2. Select items in the code:", font=('Arial', 11, 'bold'), bg=BG_MEDIUM, fg=TEXT_LIGHT).pack(pady=5)
    
    items_frame = tk.Frame(main_frame, bg=BG_MEDIUM)
    items_frame.pack()
    
    item_vars = []
    
    for i, (abbrev, name) in enumerate(ALL_ITEMS.items()):
        var = tk.StringVar(value=0)
        item_vars.append(var)
        
        cb = tk.Checkbutton(items_frame, text=f"{name} ({abbrev})", variable=var, 
                            onvalue=name, offvalue='0', 
                            fg=COLOR_MAP_ALL.get(name, TEXT_LIGHT), font=('Arial', 10, 'bold'),
                            bg=BG_MEDIUM, selectcolor='#333333', activebackground='#616161', activeforeground=TEXT_LIGHT)
        
        # Mark all 5 items by default
        var.set(name)

        cb.grid(row=i // 2, column=i % 2, sticky='w', padx=10)
    
    # Start button
    tk.Button(main_frame, text="Start Solver", command=launch_solver, 
              bg='#4CAF50', fg='white', font=('Arial', 11, 'bold')).pack(pady=20)

    config_root.mainloop()

# --- Main Solver Window (ADJUSTED) ---

def launch_main_window():
    """Creates and displays the main Solver interface."""
    global root, status_label, suggestion_canvas, log_text, orange_spinbox, gray_spinbox, attempt_comboboxes
    
    root = tk.Tk()
    root.title(f"Mastermind Solver ({GLOBAL_LENGTH} Positions, {len(GLOBAL_ITEMS)} items)")
    root.geometry("650x700") 
    root.configure(bg=BG_DARK)
    root.resizable(False, False) 

    # Styles
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('TCombobox', fieldbackground='white', background=BG_MEDIUM, foreground='black', selectbackground='lightgray', selectforeground='black')
    style.map('TCombobox', fieldbackground=[('readonly','white')])


    # --- Section 1: Header ---
    header_frame = tk.Frame(root, padx=15, pady=10, bg=BG_DARK)
    header_frame.pack(pady=10, fill=tk.X)

    tk.Label(header_frame, text=f"{GLOBAL_LENGTH}-Position Code", font=('Arial', 14, 'bold'), fg='white', bg=BG_DARK).pack()
    
    items_info = tk.Frame(header_frame, bg=BG_DARK)
    items_info.pack(pady=5)
    for name in GLOBAL_ITEMS:
        abbrev = [k for k, v in ALL_ITEMS.items() if v == name][0]
        tk.Label(items_info, text=f"{abbrev}: {name}", 
                 fg=COLOR_MAP_ALL.get(name, TEXT_LIGHT), 
                 font=('Arial', 10, 'bold'), bg=BG_DARK).pack(side=tk.LEFT, padx=8)

    # --- Section 2: Game Status (CRUCIAL LAYOUT ADJUSTMENT) ---
    status_frame = tk.Frame(root, padx=15, pady=10, bd=1, relief=tk.FLAT, bg=BG_DARK, highlightbackground=BORDER_COLOR, highlightthickness=1)
    status_frame.pack(pady=10, fill=tk.X)
    
    # Using GRID to control space precisely
    status_frame.columnconfigure(0, weight=1) # Column 0 takes remaining space
    status_frame.columnconfigure(1, weight=0) # Column 1 only takes Canvas space

    # Status Label (Left)
    tk.Label(status_frame, text="Remaining attempts:", font=('Arial', 11), bg=BG_DARK, fg=TEXT_LIGHT).grid(row=0, column=0, sticky='w', pady=5)
    status_label = tk.Label(status_frame, text="0 of 0", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_DARK)
    status_label.grid(row=1, column=0, sticky='w')

    # Suggestion Canvas (Right - WIDTH INCREASED to 450)
    suggestion_canvas = tk.Canvas(status_frame, width=450, height=40, bg=BG_MEDIUM, bd=1, relief=tk.SUNKEN, highlightthickness=0)
    suggestion_canvas.grid(row=0, column=1, rowspan=2, padx=5, sticky='e')
    suggestion_canvas.bind("<Configure>", lambda event: draw_suggestion(remaining_possibilities[0] if remaining_possibilities else [], suggestion_canvas))

    # Reset Button
    tk.Button(root, text="Reset Game", command=start_game, bg='#FFC107', fg='black', font=('Arial', 10, 'bold')).pack(pady=5)
    
    # NEW BUTTON: Change Configuration
    tk.Button(root, text="Change Configuration (Reset)", command=return_to_config, bg='#9E9E9E', fg='black', font=('Arial', 10, 'bold')).pack(pady=5)


    # --- Section 3: User Data Input ---
    input_frame = tk.Frame(root, padx=15, pady=15, bg=BG_MEDIUM)
    input_frame.pack(pady=15, fill=tk.X)

    tk.Label(input_frame, text="Last Attempt:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_MEDIUM).grid(row=0, column=0, columnspan=GLOBAL_LENGTH, pady=5)

    # Combobox for each attempt position
    attempt_comboboxes = []
    item_options_display = GLOBAL_ITEMS
    
    for i in range(GLOBAL_LENGTH):
        cb = ttk.Combobox(input_frame, values=item_options_display, state='readonly', width=10)
        cb.grid(row=1, column=i, padx=2, pady=5)
        attempt_comboboxes.append(cb)

    # Hints Obtained
    hint_label_frame = tk.Frame(input_frame, bg=BG_MEDIUM)
    hint_label_frame.grid(row=2, column=0, columnspan=GLOBAL_LENGTH, pady=10)
    tk.Label(hint_label_frame, text="Hints Obtained:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack()
    
    hint_input_frame = tk.Frame(input_frame, bg=BG_MEDIUM)
    hint_input_frame.grid(row=3, column=0, columnspan=GLOBAL_LENGTH, pady=5)

    # Oranges
    tk.Label(hint_input_frame, text="Oranges (Correct):", font=('Arial', 10), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack(side=tk.LEFT, padx=10)
    orange_spinbox = tk.Spinbox(hint_input_frame, from_=0, to=GLOBAL_LENGTH, width=3, font=('Arial', 10), bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    orange_spinbox.pack(side=tk.LEFT)

    # Grays
    tk.Label(hint_input_frame, text="Grays (Wrong Place):", font=('Arial', 10), fg=TEXT_LIGHT, bg=BG_MEDIUM).pack(side=tk.LEFT, padx=10)
    gray_spinbox = tk.Spinbox(hint_input_frame, from_=0, to=GLOBAL_LENGTH, width=3, font=('Arial', 10), bg='#333333', fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT)
    gray_spinbox.pack(side=tk.LEFT)

    # Apply Button
    tk.Button(input_frame, text="Apply Attempt and Filter Possibilities", command=process_attempt, bg='#007BFF', fg='white', font=('Arial', 11, 'bold')).grid(row=4, column=0, columnspan=GLOBAL_LENGTH, pady=15)

    # --- Section 4: History ---
    tk.Label(root, text="Attempt History:", font=('Arial', 11, 'bold'), fg=TEXT_LIGHT, bg=BG_DARK).pack(pady=5)

    log_text = tk.Text(root, height=10, width=80, state=tk.NORMAL, font=('Consolas', 9), wrap=tk.WORD, bg='#333333', fg=TEXT_LIGHT, bd=1, relief=tk.SUNKEN) 
    log_text.pack(pady=5)

    start_game() 
    root.mainloop()

# --- Program Start ---
if __name__ == "__main__":
    configure_interface()

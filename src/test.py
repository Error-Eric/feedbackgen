import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import Menu, messagebox, StringVar

# --- Menu callbacks ---
def new_file():
    messagebox.showinfo("New File", "Creating a new file...")

def open_file():
    messagebox.showinfo("Open File", "Opening a file...")

def save_file():
    messagebox.showinfo("Save File", "Saving the file...")

def exit_app():
    root.quit()

def about_app():
    messagebox.showinfo("About", "Modern Menu Bar Example")

# --- Search callback ---
def search():
    query = search_var.get()
    if query:
        messagebox.showinfo("Search", f"Searching for: {query}")
    else:
        messagebox.showwarning("Search", "Please enter a search term.")

# --- Main window ---
root = ttk.Window(themename="darkly", title="Modern Menu + Toolbar", size=(800, 600))

# ----- 1. Traditional Menu Bar -----
menubar = Menu(root)
root.config(menu=menubar)

# File menu
file_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="File", menu=file_menu)
file_menu.add_command(label="New", accelerator="Ctrl+N", command=new_file)
file_menu.add_command(label="Open", accelerator="Ctrl+O", command=open_file)
file_menu.add_command(label="Save", accelerator="Ctrl+S", command=save_file)
file_menu.add_separator()
file_menu.add_command(label="Exit", accelerator="Alt+F4", command=exit_app)

# Help menu
help_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="Help", menu=help_menu)
help_menu.add_command(label="About", command=about_app)

# ----- Keyboard shortcuts for menu items -----
def on_ctrl_n(event):
    new_file()
def on_ctrl_o(event):
    open_file()
def on_ctrl_s(event):
    save_file()

root.bind_all("<Control-n>", on_ctrl_n)
root.bind_all("<Control-o>", on_ctrl_o)
root.bind_all("<Control-s>", on_ctrl_s)

# ----- 2. Top Toolbar (with search bar) -----
toolbar = ttk.Frame(root, bootstyle="secondary", padding=10)
toolbar.pack(side=TOP, fill=X, padx=5, pady=5)

# Simple buttons (you can add more)
btn_new = ttk.Button(toolbar, text="New", bootstyle="info-outline", command=new_file)
btn_new.pack(side=LEFT, padx=2)

btn_open = ttk.Button(toolbar, text="Open", bootstyle="info-outline", command=open_file)
btn_open.pack(side=LEFT, padx=2)

btn_save = ttk.Button(toolbar, text="Save", bootstyle="info-outline", command=save_file)
btn_save.pack(side=LEFT, padx=2)

# Separator
ttk.Separator(toolbar, orient=VERTICAL).pack(side=LEFT, fill=Y, padx=5)

# Search bar
search_var = StringVar()
search_entry = ttk.Entry(toolbar, textvariable=search_var, width=30, bootstyle="primary")
search_entry.pack(side=LEFT, padx=2)
search_entry.bind("<Return>", lambda event: search())  # Press Enter to search

search_btn = ttk.Button(toolbar, text="Search", bootstyle="primary", command=search)
search_btn.pack(side=LEFT, padx=2)

# ----- Main content -----
content_label = ttk.Label(
    root,
    text="Use the menu bar, toolbar, or keyboard shortcuts:\nCtrl+N, Ctrl+O, Ctrl+S\n\nTry the search bar!",
    font=("Helvetica", 14),
    anchor=CENTER
)
content_label.pack(expand=True, fill=BOTH, padx=20, pady=20)

root.mainloop()
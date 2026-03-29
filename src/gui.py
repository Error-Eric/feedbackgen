import ttkbootstrap as ttk
import feedbackapp as fba
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.widgets.scrolled import ScrolledText, ScrolledFrame

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind('<Enter>', self.show_tip)
        self.widget.bind('<Leave>', self.hide_tip)

    def show_tip(self, event=None):
        if self.tip_window or not self.text:
            return
        self.widget.bind('<Motion>', self.relocate_tip)
        self.tip_window = tw = ttk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f'+{0}+{0}')
        label = ttk.Label(tw, text=self.text, bootstyle='dark', 
                         background='#ffffe0', relief='solid', borderwidth=2)
        label.pack(padx=1, pady=1)
        self.relocate_tip(event)

    def hide_tip(self, event=None):
        self.widget.unbind('<Motion>')
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None
    
    def relocate_tip(self, event = None):
        if self.tip_window:
            mouse_x, mouse_y = event.x_root, event.y_root
            self.tip_window.wm_geometry(f'+{mouse_x+4}+{mouse_y-self.tip_window.winfo_height()+4}')

def setup_demo(master):

    root = ttk.Frame(master, padding=10)
    style = ttk.Style()
    theme_names = style.theme_names()

    
    theme_selection = ttk.Frame(root, padding=(10, 10, 10, 0))
    theme_selection.pack(fill=X, expand=YES)

    theme_selected = ttk.Label(
        master=theme_selection, text="litera", font="-size 24 -weight bold"
    )
    theme_selected.pack(side=LEFT)

    lbl = ttk.Label(theme_selection, text="Theme:")
    theme_cbo = ttk.Combobox(
        master=theme_selection,
        values=theme_names,
        width=7
    )
    theme_cbo.pack(padx=10, side=RIGHT)
    theme_cbo.current(theme_names.index(style.theme.name))
    lbl.pack(side=RIGHT)

    ttk.Separator(root).pack(fill=X, pady=10, padx=10)

    search_entry = ttk.Entry(master = theme_selection, width=25)
    search_entry.pack(anchor=CENTER)
    def start_search(event):
        search_entry.focus_set()
        search_entry.after(10, lambda: search_entry.select_range(0, 'end'))
        return "break"
    master.bind("<Control-f>", start_search)

    def change_theme(e):
        t = theme_cbo.get()
        style.theme_use(t)
        theme_selected.configure(text=t)
        theme_cbo.selection_clear()
        default.focus_set()

    theme_cbo.bind("<<ComboboxSelected>>", change_theme)

    lframe = ttk.Frame(root, padding=5)
    lframe.pack(side=LEFT, fill=BOTH, expand=YES)

    rframe = ttk.Frame(root, padding=5)
    rframe.pack(side=RIGHT, fill=BOTH, expand=YES)

    file_manage = ttk.Labelframe(
        master=lframe, text="File management", padding=10
    )
    file_manage.pack(fill=X, side=TOP)

    file1_frame = ttk.Frame(file_manage, padding = 2)
    file1_frame.pack(fill=X, side=TOP)
    file1_open = ttk.Button(file1_frame, text="Schedule form", width=15)
    file1_open.pack(side=LEFT, expand=NO, padx=5, fill=X)
    file1_open_tip = ToolTip(file1_open, "Open the schedule form")
    file1_new = ttk.Button(file1_frame, text="+")
    file1_new.pack(side=LEFT, expand=NO, padx=5, fill=X)
    file1_new_tip = ToolTip(file1_new, "Create a new schedule form")
    file1_text = ttk.Label(file1_frame, text="Schedule 1.xlsx")
    file1_text.pack(side=RIGHT, expand=YES, padx=5, fill=X)

    file2_frame = ttk.Frame(file_manage, padding = 2)
    file2_frame.pack(fill=X, side=TOP)
    file2_open = ttk.Button(file2_frame, text="Feedback form", width=15)
    file2_open.pack(side=LEFT, expand=NO, padx=5, fill=X)
    file2_open_tip = ToolTip(file2_open, "Open the Feedback form")
    file2_new = ttk.Button(file2_frame, text="+")
    file2_new.pack(side=LEFT, expand=NO, padx=5, fill=X)
    file2_new_tip = ToolTip(file2_new, "Create a new Feedback form")
    file2_text = ttk.Label(file2_frame, text="Feedback 1.xlsx")
    file2_text.pack(side=RIGHT, expand=YES, padx=5, fill=X)

    # Don't mind the bottons, they're just place holders

    rb_group = ttk.Labelframe(
        lframe, text="Feedback Form", padding=10, width= 150
    )
    rb_group.pack(fill=BOTH, pady=10, side=TOP)
    
    # I want this to shrink first when horizontally shrinked, how? May change this file or feedbackapp
    # (compress the table, not the cell width first, cuz it should be horizontally scrollable)
    feedbackapp = fba.FeedbackApp(rb_group)

    # Don't mind the bottons, they're just place holders
    btn_group = ttk.Labelframe(master=rframe, text="Buttons", padding=(10, 5))
    btn_group.pack(fill=X)

    menu = ttk.Menu(root)
    for i, t in enumerate(style.theme_names()):
        menu.add_radiobutton(label=t, value=i)

    default = ttk.Button(master=btn_group, text="solid button")
    default.pack(fill=X, pady=5)
    default.focus_set()

    mb = ttk.Menubutton(
        master=btn_group,
        text="solid menubutton",
        bootstyle=SECONDARY,
        menu=menu,
    )
    mb.pack(fill=X, pady=5)

    cb = ttk.Checkbutton(
        master=btn_group,
        text="solid toolbutton",
        bootstyle=(SUCCESS, TOOLBUTTON),
    )
    cb.invoke()
    cb.pack(fill=X, pady=5)

    ob = ttk.Button(
        master=btn_group,
        text="outline button",
        bootstyle=(INFO, OUTLINE),
        command=lambda: Messagebox.ok("You pushed an outline button"),
    )
    ob.pack(fill=X, pady=5)

    mb = ttk.Menubutton(
        master=btn_group,
        text="outline menubutton",
        bootstyle=(WARNING, OUTLINE),
        menu=menu,
    )
    mb.pack(fill=X, pady=5)

    cb = ttk.Checkbutton(
        master=btn_group,
        text="outline toolbutton",
        bootstyle=(SUCCESS, OUTLINE, TOOLBUTTON),
    )
    cb.pack(fill=X, pady=5)

    lb = ttk.Button(master=btn_group, text="link button", bootstyle=LINK)
    lb.pack(fill=X, pady=5)

    cb1 = ttk.Checkbutton(
        master=btn_group,
        text="rounded toggle",
        bootstyle=(SUCCESS, ROUND, TOGGLE),
    )
    cb1.invoke()
    cb1.pack(fill=X, pady=5)

    cb2 = ttk.Checkbutton(
        master=btn_group, text="squared toggle", bootstyle=(SQUARE, TOGGLE)
    )
    cb2.pack(fill=X, pady=5)
    cb2.invoke()

    input_group = ttk.Labelframe(
        master=rframe, text="Other input widgets", padding=10
    )
    input_group.pack(fill=BOTH, pady=(10, 5), expand=YES)
    entry = ttk.Entry(input_group)
    entry.pack(fill=X)
    entry.insert(END, "entry widget")

    password = ttk.Entry(master=input_group, show="•")
    password.pack(fill=X, pady=5)
    password.insert(END, "password")

    spinbox = ttk.Spinbox(master=input_group, from_=0, to=100)
    spinbox.pack(fill=X)
    spinbox.set(45)

    cbo = ttk.Combobox(
        master=input_group,
        values=theme_names,
        exportselection=False,
    )
    cbo.pack(fill=X, pady=5)
    cbo.current(theme_names.index(style.theme.name))

    de = ttk.DateEntry(input_group)
    de.pack(fill=X)

    return root


if __name__ == "__main__":
    app = ttk.Window("ttkbootstrap widget demo")

    bagel = setup_demo(app)
    bagel.pack(fill=BOTH, expand=YES)

    app.mainloop()

import ttkbootstrap as tb
from tkinter import font as tkfont

class ExcelCell(tb.Text):
    """A ttkbootstrap Text widget styled as an Excel cell with rich formatting."""

    def __init__(self, master, value="", width=10, height=1, **kwargs):
        # Text widget options (no 'justify' here!)
        kwargs.setdefault("wrap", "none")
        kwargs.setdefault("borderwidth", 1)
        kwargs.setdefault("relief", "solid")
        kwargs.setdefault("width", width)
        kwargs.setdefault("height", height)

        super().__init__(master, **kwargs)

        # Insert initial value
        self.insert("1.0", value)

        # Create and apply a center-alignment tag by default
        self.tag_configure("center", justify="center")
        self.tag_add("center", "1.0", "end")

        # For rich formatting: unique tags
        self._tag_counter = 0

        # Keep cell behaviour clean
        self.bind("<Return>", self._on_return)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Key>", self._on_key, add=True)   # prevent newlines

    # ------------------------------------------------------------------
    # Whole‑cell styling (background, default font, default text colour)
    # ------------------------------------------------------------------
    def set_background(self, color):
        """Set background colour of the entire cell."""
        self.config(bg=color)

    def set_default_font(self, font_spec):
        """Set the default font for the whole cell."""
        if isinstance(font_spec, tuple):
            font_spec = tkfont.Font(family=font_spec[0], size=font_spec[1],
                                    weight=font_spec[2] if len(font_spec) > 2 else "normal")
        self.config(font=font_spec)

    def set_default_text_color(self, color):
        """Set the default text colour for the whole cell."""
        self.config(fg=color)

    def set_alignment(self, align="center"):
        """Change horizontal alignment of all text in the cell.
        align can be 'left', 'center', or 'right'."""
        # Remove previous alignment tag if any
        for tag in self.tag_names():
            if tag in ("left", "center", "right"):
                self.tag_delete(tag)
        # Create and apply new alignment tag
        self.tag_configure(align, justify=align)
        self.tag_add(align, "1.0", "end")

    # ------------------------------------------------------------------
    # Rich formatting (different colours / fonts inside the same cell)
    # ------------------------------------------------------------------
    def _get_tag(self, color=None, font_spec=None):
        """Create a unique tag with optional color and font."""
        tag_name = f"rich_tag_{self._tag_counter}"
        self._tag_counter += 1
        if color:
            self.tag_config(tag_name, foreground=color)
        if font_spec:
            if isinstance(font_spec, tuple):
                font_obj = tkfont.Font(family=font_spec[0], size=font_spec[1],
                                       weight=font_spec[2] if len(font_spec) > 2 else "normal")
            else:
                font_obj = font_spec
            self.tag_config(tag_name, font=font_obj)
        return tag_name

    def insert_colored_text(self, text, color, position="insert"):
        """Insert text at given position with a specific colour."""
        tag = self._get_tag(color=color)
        self.insert(position, text, tag)
        return tag

    def insert_formatted_text(self, text, color=None, font_spec=None, position="insert"):
        """Insert text with colour and/or font at given position."""
        tag = self._get_tag(color=color, font_spec=font_spec)
        self.insert(position, text, tag)
        return tag

    def set_range_color(self, start, end, color):
        """Apply a colour to a range of characters."""
        tag = self._get_tag(color=color)
        self.tag_add(tag, start, end)
        return tag

    def set_range_font(self, start, end, font_spec):
        """Apply a font to a range of characters."""
        tag = self._get_tag(font_spec=font_spec)
        self.tag_add(tag, start, end)
        return tag

    def clear_formatting(self):
        """Remove all rich formatting tags, leaving only plain text."""
        for tag in self.tag_names():
            if tag.startswith("rich_tag_"):
                self.tag_delete(tag)

    # ------------------------------------------------------------------
    # Cell content management
    # ------------------------------------------------------------------
    def set_value(self, text):
        """Replace entire cell content with plain text (formatting lost)."""
        self.delete("1.0", "end")
        self.insert("1.0", text)
        self.clear_formatting()
        # Re‑apply the current alignment tag
        current_align = "center"  # or store as instance variable
        self.set_alignment(current_align)

    def get_value(self):
        """Return the raw text (without any tags)."""
        return self.get("1.0", "end-1c")

    # ------------------------------------------------------------------
    # Cell size control
    # ------------------------------------------------------------------
    def set_cell_size(self, width=None, height=None):
        """Change the visible width (in characters) and height (in lines)."""
        if width is not None:
            self.config(width=width)
        if height is not None:
            self.config(height=height)

    # ------------------------------------------------------------------
    # Internal event handlers (to keep cell behaviour)
    # ------------------------------------------------------------------
    def _on_return(self, event):
        self.tk_focusNext().focus()
        return "break"   # prevent newline

    def _on_focus_out(self, event):
        pass   # optional: store value on focus out

    def _on_key(self, event):
        if event.keysym == "Return":
            return "break"

if __name__ == "__main__":
    root = tb.Window(themename="superhero")

    # Create a cell with custom size and default centre alignment
    cell = ExcelCell(root, value="Mixed colours", width=20, height=2)
    cell.pack(padx=10, pady=10)

    # Whole‑cell styling
    cell.set_background("#e6f0fa")
    cell.set_default_font(("Segoe UI", 11))
    cell.set_default_text_color("black")

    # Insert differently coloured text
    cell.insert_colored_text("un", "red")                     # "un" in red
    cell.insert_colored_text(" is ", "black")                 # plain text
    cell.insert_colored_text("acceptable", "blue")            # "acceptable" in blue

    # Or set a range's colour after inserting
    cell.set_range_color("1.6", "1.10", "green")             # changes "acceptable" to green

    root.mainloop()
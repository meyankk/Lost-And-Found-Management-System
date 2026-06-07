import customtkinter as ctk
from tkinter import messagebox
from db_config import get_connection
from datetime import date


ctk.set_appearance_mode("dark")  # Modes: "system", "dark", "light"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"



def extract_keywords(text):
    words = [w.strip() for w in text.lower().split() if len(w.strip()) > 2]
    return list(dict.fromkeys(words))


def find_matches_for_found(title, description, category_id, location_found):
    """Improved matching: ONLY title + description keyword similarity."""
    
    conn = get_connection()
    if conn is None:
        return []

    cursor = conn.cursor()

    title_keywords = extract_keywords(title)
    desc_keywords = extract_keywords(description)
    clauses = []
    params = []

    # Title keyword matching
    for kw in title_keywords:
        clauses.append("LOWER(title) LIKE %s")
        params.append(f"%{kw}%")

    # Description keyword matching
    for kw in desc_keywords:
        clauses.append("LOWER(description) LIKE %s")
        params.append(f"%{kw}%")

    if not clauses:
        return []

    query = """
        SELECT id, title, description, location_lost, date_lost, contact_info
        FROM lost_item
        WHERE """ + " OR ".join(clauses) + " LIMIT 20"

    cursor.execute(query, params)
    result = cursor.fetchall()
    conn.close()
    return result


# ---------------------- DB FUNCTIONS ----------------------


def fetch_categories():
    conn = get_connection()
    if conn is None:
        return []
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM category")
    data = cursor.fetchall()
    conn.close()
    return data


def insert_lost_item(title, desc, cat_id, loc, date_l, contact):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''INSERT INTO lost_item (title, description, category_id, location_lost, date_lost, contact_info)
               VALUES (%s, %s, %s, %s, %s, %s)'''
    cursor.execute(query, (title, desc, cat_id, loc, date_l, contact))
    conn.commit()
    conn.close()


def insert_found_item(title, desc, cat_id, loc, date_f, contact):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''INSERT INTO found_item (title, description, category_id, location_found, date_found, contact_info)
               VALUES (%s, %s, %s, %s, %s, %s)'''
    cursor.execute(query, (title, desc, cat_id, loc, date_f, contact))
    conn.commit()
    conn.close()


def fetch_lost_items(filter_title=None, filter_cat_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    base = '''SELECT li.id, li.title, c.name, li.location_lost, li.date_lost, li.contact_info 
              FROM lost_item li LEFT JOIN category c ON li.category_id = c.id'''
    params = []
    where_clauses = []

    if filter_title:
        where_clauses.append("li.title LIKE %s")
        params.append(f"%{filter_title}%")

    if filter_cat_id:
        where_clauses.append("li.category_id = %s")
        params.append(filter_cat_id)

    if where_clauses:
        base += " WHERE " + " AND ".join(where_clauses)

    cursor.execute(base, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def fetch_found_items(filter_title=None, filter_cat_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    base = '''SELECT fi.id, fi.title, c.name, fi.location_found, fi.date_found, fi.contact_info 
              FROM found_item fi LEFT JOIN category c ON fi.category_id = c.id'''
    params = []
    where_clauses = []

    if filter_title:
        where_clauses.append("fi.title LIKE %s")
        params.append(f"%{filter_title}%")

    if filter_cat_id:
        where_clauses.append("fi.category_id = %s")
        params.append(filter_cat_id)

    if where_clauses:
        base += " WHERE " + " AND ".join(where_clauses)

    cursor.execute(base, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


# ---------------------- CUSTOM TABLE WIDGET ----------------------


class CTkTable(ctk.CTkFrame):
    """Custom table widget for CustomTkinter"""
    def __init__(self, master, columns, **kwargs):
        super().__init__(master, **kwargs)
        
        self.columns = columns
        self.rows_data = []
        
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color=("gray75", "gray25"))
        self.header_frame.pack(fill="x", padx=2, pady=2)
        
        for idx, col in enumerate(columns):
            label = ctk.CTkLabel(
                self.header_frame,
                text=col,
                font=ctk.CTkFont(size=13, weight="bold"),
                width=120
            )
            label.grid(row=0, column=idx, padx=5, pady=8, sticky="w")
        
        # Scrollable frame for rows
        self.scroll_frame = ctk.CTkScrollableFrame(self, height=300)
        self.scroll_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
    def insert_row(self, values):
        row_idx = len(self.rows_data)
        self.rows_data.append(values)
        
        # Alternate row colors
        fg_color = ("gray90", "gray20") if row_idx % 2 == 0 else ("white", "gray17")
        row_frame = ctk.CTkFrame(self.scroll_frame, fg_color=fg_color)
        row_frame.pack(fill="x", pady=1)
        
        for idx, value in enumerate(values):
            label = ctk.CTkLabel(
                row_frame,
                text=str(value),
                font=ctk.CTkFont(size=12),
                width=120,
                anchor="w"
            )
            label.grid(row=0, column=idx, padx=5, pady=6, sticky="w")
    
    def clear_rows(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.rows_data = []


# ---------------------- APP CLASS ----------------------


class LostFoundApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Lost & Found Management System")
        self.geometry("1000x650")
        
        # Center window
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        self.create_home()

    # ---------- BASIC UI -----------
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_home(self):
        self.clear_window()
        
        # Main container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=40, pady=40)
        
        # Title
        title = ctk.CTkLabel(
            container,
            text="🔍 Lost & Found Management System",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        title.pack(pady=(0, 40))
        
        # Button frame
        button_frame = ctk.CTkFrame(container, fg_color="transparent")
        button_frame.pack(expand=True)
        
        # Buttons
        buttons = [
            ("📝 Add Lost Item", self.add_lost_page),
            ("✅ Add Found Item", self.add_found_page),
            ("📋 View Lost Items", self.view_lost_page),
            ("📋 View Found Items", self.view_found_page)
        ]
        
        for text, command in buttons:
            btn = ctk.CTkButton(
                button_frame,
                text=text,
                command=command,
                font=ctk.CTkFont(size=16, weight="bold"),
                height=50,
                width=350,
                corner_radius=10
            )
            btn.pack(pady=10)

    # ---------------------- ADD LOST PAGE ----------------------

    def add_lost_page(self):
        self.clear_window()
        
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=("gray85", "gray15"))
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="📝 Add Lost Item",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Form container with scrollable frame
        form_container = ctk.CTkScrollableFrame(self)
        form_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        categories = fetch_categories()
        cat_names = [c[1] for c in categories]
        
        # Form fields
        entries = {}
        labels_list = ["Title", "Description", "Category", "Location Lost", "Date Lost", "Contact Info"]
        
        for idx, lbl in enumerate(labels_list):
            # Label
            label = ctk.CTkLabel(
                form_container,
                text=lbl + ":",
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            )
            label.grid(row=idx, column=0, pady=15, padx=(0, 20), sticky="w")
            
            # Input
            if lbl == "Description":
                entry = ctk.CTkTextbox(form_container, width=400, height=100)
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            elif lbl == "Category":
                entry = ctk.CTkComboBox(
                    form_container,
                    values=cat_names,
                    width=400,
                    state="readonly"
                )
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            else:
                entry = ctk.CTkEntry(form_container, width=400, height=35)
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            
            entries[lbl] = entry
        
        # Buttons frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        def submit():
            title = entries["Title"].get().strip()
            desc = entries["Description"].get("1.0", "end").strip()
            cat_val = entries["Category"].get()
            loc = entries["Location Lost"].get().strip()
            date_l = entries["Date Lost"].get().strip() or str(date.today())
            contact = entries["Contact Info"].get().strip()
            
            if not title:
                messagebox.showerror("Error", "Title is required!")
                return
            
            cat_id = None
            for c in categories:
                if c[1] == cat_val:
                    cat_id = c[0]
            
            insert_lost_item(title, desc, cat_id, loc, date_l, contact)
            messagebox.showinfo("Success", "Lost item added successfully!")
            self.create_home()
        
        submit_btn = ctk.CTkButton(
            btn_frame,
            text="Submit",
            command=submit,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=150,
            height=40
        )
        submit_btn.pack(side="left", padx=10)
        
        back_btn = ctk.CTkButton(
            btn_frame,
            text="Back",
            command=self.create_home,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        )
        back_btn.pack(side="left", padx=10)

    # ---------------------- ADD FOUND PAGE ----------------------

    def add_found_page(self):
        self.clear_window()
        
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=("gray85", "gray15"))
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="✅ Add Found Item",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Form container
        form_container = ctk.CTkScrollableFrame(self)
        form_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        categories = fetch_categories()
        cat_names = [c[1] for c in categories]
        
        # Form fields
        entries = {}
        labels_list = ["Title", "Description", "Category", "Location Found", "Date Found", "Contact Info"]
        
        for idx, lbl in enumerate(labels_list):
            label = ctk.CTkLabel(
                form_container,
                text=lbl + ":",
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            )
            label.grid(row=idx, column=0, pady=15, padx=(0, 20), sticky="w")
            
            if lbl == "Description":
                entry = ctk.CTkTextbox(form_container, width=400, height=100)
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            elif lbl == "Category":
                entry = ctk.CTkComboBox(
                    form_container,
                    values=cat_names,
                    width=400,
                    state="readonly"
                )
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            else:
                entry = ctk.CTkEntry(form_container, width=400, height=35)
                entry.grid(row=idx, column=1, pady=15, sticky="w")
            
            entries[lbl] = entry
        
        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        def submit():
            title = entries["Title"].get().strip()
            desc = entries["Description"].get("1.0", "end").strip()
            category_val = entries["Category"].get()
            loc = entries["Location Found"].get().strip()
            date_f = entries["Date Found"].get().strip() or str(date.today())
            contact = entries["Contact Info"].get().strip()
            
            if not title:
                messagebox.showerror("Error", "Title is required!")
                return
            
            cat_id = None
            for c in categories:
                if c[1] == category_val:
                    cat_id = c[0]
            
            # FIND MATCHES BEFORE INSERTING
            matches = find_matches_for_found(title, desc, cat_id, loc)
            
            if matches:
                self.show_match_decision_popup(
                    matches,
                    (title, desc, cat_id, loc, date_f, contact)
                )
            else:
                insert_found_item(title, desc, cat_id, loc, date_f, contact)
                messagebox.showinfo("Success", "Found item added successfully!")
                self.create_home()
        
        submit_btn = ctk.CTkButton(
            btn_frame,
            text="Submit",
            command=submit,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=150,
            height=40
        )
        submit_btn.pack(side="left", padx=10)
        
        back_btn = ctk.CTkButton(
            btn_frame,
            text="Back",
            command=self.create_home,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        )
        back_btn.pack(side="left", padx=10)

    # ---------------------- POPUP FOR MATCH DECISION ----------------------

    def show_match_decision_popup(self, matches, pending_found):
        """
        Popup shows matching lost items.
        Button 'Done' → cancel insert
        Button 'Add' → insert found item
        """
        title_p, desc_p, cat_p, loc_p, date_p, contact_p = pending_found
        
        # Create popup window
        popup = ctk.CTkToplevel(self)
        popup.title("Similar Lost Items Found")
        popup.geometry("700x500")
        popup.transient(self)
        popup.grab_set()
        
        # Center popup
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (350)
        y = (popup.winfo_screenheight() // 2) - (250)
        popup.geometry(f'700x500+{x}+{y}')
        
        # Header
        header = ctk.CTkLabel(
            popup,
            text="⚠️ Possible Match Found!",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        header.pack(pady=20)
        
        info = ctk.CTkLabel(
            popup,
            text="The following lost items might match your found item:",
            font=ctk.CTkFont(size=13)
        )
        info.pack(pady=(0, 10))
        
        # Table
        table = CTkTable(popup, columns=["ID", "Title", "Location", "Contact"])
        table.pack(fill="both", expand=True, padx=20, pady=10)
        
        for row in matches:
            lost_id, lost_title, lost_desc, lost_loc, lost_date, lost_contact = row
            table.insert_row([lost_id, lost_title, lost_loc, lost_contact])
        
        # Buttons
        btn_frame = ctk.CTkFrame(popup, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        def do_add():
            insert_found_item(title_p, desc_p, cat_p, loc_p, date_p, contact_p)
            messagebox.showinfo("Success", "Found item added successfully!")
            popup.destroy()
            self.create_home()
        
        add_btn = ctk.CTkButton(
            btn_frame,
            text="Add Anyway",
            command=do_add,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=150,
            height=40
        )
        add_btn.pack(side="left", padx=10)
        
        done_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=popup.destroy,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        )
        done_btn.pack(side="left", padx=10)

    # ---------------------- VIEW LOST ITEMS ----------------------

    def view_lost_page(self):
        self.clear_window()
        
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=("gray85", "gray15"))
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="📋 Lost Items",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Main content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Search frame
        search_frame = ctk.CTkFrame(content, fg_color=("gray90", "gray10"))
        search_frame.pack(fill="x", pady=(0, 15))
        
        categories = fetch_categories()
        cat_vals = ["All"] + [c[1] for c in categories]
        
        # Search title
        ctk.CTkLabel(
            search_frame,
            text="Search Title:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        search_entry = ctk.CTkEntry(search_frame, width=250, height=35)
        search_entry.grid(row=0, column=1, padx=10, pady=15)
        
        # Category filter
        ctk.CTkLabel(
            search_frame,
            text="Category:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=2, padx=15, pady=15, sticky="w")
        
        cat_combo = ctk.CTkComboBox(
            search_frame,
            values=cat_vals,
            width=200,
            height=35,
            state="readonly"
        )
        cat_combo.set("All")
        cat_combo.grid(row=0, column=3, padx=10, pady=15)
        
        # Table
        table = CTkTable(content, columns=["ID", "Title", "Category", "Location", "Date", "Contact"])
        table.pack(fill="both", expand=True)
        
        def populate(rows):
            table.clear_rows()
            for row in rows:
                table.insert_row(row)
        
        def do_search():
            title_search = search_entry.get().strip()
            cat = cat_combo.get()
            cat_id = None
            
            if cat != "All":
                for c in categories:
                    if c[1] == cat:
                        cat_id = c[0]
            
            rows = fetch_lost_items(title_search or None, cat_id)
            populate(rows)
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            command=do_search,
            font=ctk.CTkFont(size=13, weight="bold"),
            width=120,
            height=35
        )
        search_btn.grid(row=0, column=4, padx=15, pady=15)
        
        # Initial populate
        populate(fetch_lost_items())
        
        # Back button
        back_btn = ctk.CTkButton(
            self,
            text="← Back",
            command=self.create_home,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        )
        back_btn.pack(pady=(0, 20))

    # ---------------------- VIEW FOUND ITEMS ----------------------

    def view_found_page(self):
        self.clear_window()
        
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=("gray85", "gray15"))
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(
            header,
            text="📋 Found Items",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=20)
        
        # Main content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Search frame
        search_frame = ctk.CTkFrame(content, fg_color=("gray90", "gray10"))
        search_frame.pack(fill="x", pady=(0, 15))
        
        categories = fetch_categories()
        cat_vals = ["All"] + [c[1] for c in categories]
        
        # Search title
        ctk.CTkLabel(
            search_frame,
            text="Search Title:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        search_entry = ctk.CTkEntry(search_frame, width=250, height=35)
        search_entry.grid(row=0, column=1, padx=10, pady=15)
        
        # Category filter
        ctk.CTkLabel(
            search_frame,
            text="Category:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=2, padx=15, pady=15, sticky="w")
        
        cat_combo = ctk.CTkComboBox(
            search_frame,
            values=cat_vals,
            width=200,
            height=35,
            state="readonly"
        )
        cat_combo.set("All")
        cat_combo.grid(row=0, column=3, padx=10, pady=15)
        
        # Table
        table = CTkTable(content, columns=["ID", "Title", "Category", "Location", "Date", "Contact"])
        table.pack(fill="both", expand=True)
        
        def populate(rows):
            table.clear_rows()
            for row in rows:
                table.insert_row(row)
        
        def do_search():
            title_search = search_entry.get().strip()
            cat = cat_combo.get()
            cat_id = None
            
            if cat != "All":
                for c in categories:
                    if c[1] == cat:
                        cat_id = c[0]
            
            rows = fetch_found_items(title_search or None, cat_id)
            populate(rows)
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            command=do_search,
            font=ctk.CTkFont(size=13, weight="bold"),
            width=120,
            height=35
        )
        search_btn.grid(row=0, column=4, padx=15, pady=15)
        
        # Initial populate
        populate(fetch_found_items())
        
        # Back button
        back_btn = ctk.CTkButton(
            self,
            text="← Back",
            command=self.create_home,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        )
        back_btn.pack(pady=(0, 20))


# ---------------------- RUN APP ----------------------


if __name__ == "__main__":
    app = LostFoundApp()
    app.mainloop()

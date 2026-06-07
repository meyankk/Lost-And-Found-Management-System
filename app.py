import tkinter as tk
from tkinter import ttk, messagebox
from db_config import get_connection
from datetime import date

# ---------------------- MATCHING IMPROVED ----------------------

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

# ---------------------- APP CLASS ----------------------

class LostFoundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lost & Found Management System")
        self.geometry("900x600")
        self.resizable(False, False)
        self.setup_style()
        self.create_home()

    # ---------- BASIC UI -----------
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use('clam')
        except:
            pass

        style.configure('TLabel', font=("Arial", 11))
        style.configure('Title.TLabel', font=("Arial", 20, "bold"))
        style.configure('Heading.TLabel', font=("Arial", 14, "bold"))
        style.configure('Accent.TButton', padding=6, font=("Arial", 11, "bold"))
        style.configure('Treeview', rowheight=24)

    def create_home(self):
        self.clear_window()
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Lost & Found Management System", style='Title.TLabel').pack(pady=10)
        ttk.Button(container, text="Add Lost Item", command=self.add_lost_page, style="Accent.TButton", width=30).pack(pady=5)
        ttk.Button(container, text="Add Found Item", command=self.add_found_page, width=30).pack(pady=5)
        ttk.Button(container, text="View Lost Items", command=self.view_lost_page, width=30).pack(pady=5)
        ttk.Button(container, text="View Found Items", command=self.view_found_page, width=30).pack(pady=5)

    # ---------------------- ADD FOUND PAGE ----------------------

    def add_found_page(self):
        self.clear_window()
        ttk.Label(self, text="Add Found Item", style='Heading.TLabel').pack(pady=10)
        categories = fetch_categories()
        form = ttk.Frame(self, padding=20)
        form.pack()

        labels = ["Title", "Description", "Category", "Location Found", "Date Found", "Contact Info"]
        cat_names = [c[1] for c in categories]
        entries = {}

        for i, lbl in enumerate(labels):
            ttk.Label(form, text=lbl).grid(row=i, column=0, pady=6, sticky='w')

            if lbl == "Description":
                txt = tk.Text(form, width=40, height=4)
                txt.grid(row=i, column=1)
                entries[lbl] = txt
            elif lbl == "Category":
                combo = ttk.Combobox(form, values=cat_names, width=37, state="readonly")
                combo.grid(row=i, column=1)
                entries[lbl] = combo
            else:
                e = ttk.Entry(form, width=40)
                e.grid(row=i, column=1)
                entries[lbl] = e

        def submit():
            title = entries["Title"].get().strip()
            desc = entries["Description"].get("1.0", tk.END).strip()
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

        ttk.Button(self, text="Submit", style="Accent.TButton", command=submit).pack(pady=10)
        ttk.Button(self, text="Back", command=self.create_home).pack()

    # ---------------------- POPUP FOR MATCH DECISION ----------------------

    def show_match_decision_popup(self, matches, pending_found):
        """
        Popup shows matching lost items.
        Button 'Done' → cancel insert
        Button 'Add' → insert found item
        """
        title_p, desc_p, cat_p, loc_p, date_p, contact_p = pending_found

        top = tk.Toplevel(self)
        top.title("Similar Lost Items Found")
        top.geometry("520x360")

        ttk.Label(top, text="Possible Match Found!", style="Heading.TLabel").pack(pady=8)

        cols = ("ID", "Title", "Location", "Contact")
        tree = ttk.Treeview(top, columns=cols, show='headings', height=8)

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor='w')

        for row in matches:
            lost_id, lost_title, lost_desc, lost_loc, lost_date, lost_contact = row
            tree.insert("", tk.END, values=(lost_id, lost_title, lost_loc, lost_contact))

        tree.pack(pady=5, padx=10, fill='both', expand=True)

        btns = ttk.Frame(top)
        btns.pack(pady=10)

        def do_add():
            insert_found_item(title_p, desc_p, cat_p, loc_p, date_p, contact_p)
            messagebox.showinfo("Success", "Found item added successfully!")
            top.destroy()
            self.create_home()

        ttk.Button(btns, text="Add", style="Accent.TButton", command=do_add).pack(side='left', padx=6)
        ttk.Button(btns, text="Done", command=top.destroy).pack(side='left', padx=6)

    # ---------------------- OTHER PAGES (LOST/FOUND VIEW + EDIT) ----------------------
    # (NO CHANGE REQUIRED FOR YOUR FEATURE — same as original)

    def add_lost_page(self):
        self.clear_window()
        ttk.Label(self, text="Add Lost Item", style='Heading.TLabel').pack(pady=10)
        categories = fetch_categories()
        form = ttk.Frame(self, padding=20)
        form.pack()

        labels = ["Title", "Description", "Category", "Location Lost", "Date Lost", "Contact Info"]
        cat_names = [c[1] for c in categories]
        entries = {}

        for i, lbl in enumerate(labels):
            ttk.Label(form, text=lbl).grid(row=i, column=0, pady=6, sticky='w')
            if lbl == "Description":
                txt = tk.Text(form, width=40, height=4)
                txt.grid(row=i, column=1)
                entries[lbl] = txt
            elif lbl == "Category":
                combo = ttk.Combobox(form, values=cat_names, width=37, state="readonly")
                combo.grid(row=i, column=1)
                entries[lbl] = combo
            else:
                e = ttk.Entry(form, width=40)
                e.grid(row=i, column=1)
                entries[lbl] = e

        def submit():
            title = entries["Title"].get().strip()
            desc = entries["Description"].get("1.0", tk.END).strip()
            cat_val = entries["Category"].get()
            loc = entries["Location Lost"].get().strip()
            date_l = entries["Date Lost"].get().strip() or str(date.today())
            contact = entries["Contact Info"].get().strip()

            if not title:
                messagebox.showerror("Error", "Title required!")
                return

            cat_id = None
            for c in categories:
                if c[1] == cat_val:
                    cat_id = c[0]

            insert_lost_item(title, desc, cat_id, loc, date_l, contact)
            messagebox.showinfo("Success", "Lost item added!")
            self.create_home()

        ttk.Button(self, text="Submit", style="Accent.TButton", command=submit).pack(pady=10)
        ttk.Button(self, text="Back", command=self.create_home).pack()

    # ---------------------- VIEW LOST ITEMS ----------------------

    def view_lost_page(self):
        self.clear_window()
        ttk.Label(self, text="Lost Items", style='Heading.TLabel').pack(pady=10)

        categories = fetch_categories()
        table_frame = ttk.Frame(self)
        table_frame.pack(fill='both', expand=True, padx=10)

        search_frame = ttk.Frame(self)
        search_frame.pack(pady=5)

        ttk.Label(search_frame, text="Search Title:").pack(side='left')
        search_entry = ttk.Entry(search_frame, width=30)
        search_entry.pack(side='left', padx=5)

        ttk.Label(search_frame, text="Category:").pack(side='left', padx=5)
        cat_vals = [""] + [c[1] for c in categories]
        cat_combo = ttk.Combobox(search_frame, values=cat_vals, width=20, state="readonly")
        cat_combo.current(0)
        cat_combo.pack(side='left')

        def do_search():
            title = search_entry.get().strip()
            cat = cat_combo.get()
            cat_id = None
            for c in categories:
                if c[1] == cat:
                    cat_id = c[0]
            rows = fetch_lost_items(title or None, cat_id)
            populate(rows)

        ttk.Button(search_frame, text="Search", command=do_search).pack(side='left', padx=5)

        cols = ("ID", "Title", "Category", "Location", "Date", "Contact")
        tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        vsb = ttk.Scrollbar(table_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor='w')

        tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        def populate(rows):
            for i in tree.get_children():
                tree.delete(i)
            for row in rows:
                tree.insert("", tk.END, values=row)

        populate(fetch_lost_items())

        ttk.Button(self, text="Back", command=self.create_home).pack(pady=10)

    # ---------------------- VIEW FOUND ITEMS ----------------------

    def view_found_page(self):
        self.clear_window()
        ttk.Label(self, text="Found Items", style='Heading.TLabel').pack(pady=10)

        categories = fetch_categories()
        table_frame = ttk.Frame(self)
        table_frame.pack(fill='both', expand=True, padx=10)

        search_frame = ttk.Frame(self)
        search_frame.pack(pady=5)

        ttk.Label(search_frame, text="Search Title:").pack(side='left')
        search_entry = ttk.Entry(search_frame, width=30)
        search_entry.pack(side='left', padx=5)

        ttk.Label(search_frame, text="Category:").pack(side='left', padx=5)
        cat_vals = [""] + [c[1] for c in categories]
        cat_combo = ttk.Combobox(search_frame, values=cat_vals, width=20, state="readonly")
        cat_combo.current(0)
        cat_combo.pack(side='left')

        def do_search():
            title = search_entry.get().strip()
            cat = cat_combo.get()
            cat_id = None
            for c in categories:
                if c[1] == cat:
                    cat_id = c[0]
            rows = fetch_found_items(title or None, cat_id)
            populate(rows)

        ttk.Button(search_frame, text="Search", command=do_search).pack(side='left', padx=5)

        cols = ("ID", "Title", "Category", "Location", "Date", "Contact")
        tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        vsb = ttk.Scrollbar(table_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor='w')

        tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        def populate(rows):
            for i in tree.get_children():
                tree.delete(i)
            for row in rows:
                tree.insert("", tk.END, values=row)

        populate(fetch_found_items())

        ttk.Button(self, text="Back", command=self.create_home).pack(pady=10)


# ---------------------- RUN APP ----------------------

if __name__ == "__main__":
    app = LostFoundApp()
    app.mainloop()

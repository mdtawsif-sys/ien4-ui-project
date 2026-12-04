import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import csv
from .database import TaskDatabase

BG = "#F3F6FC"
NAVY = "#172B4D"
BLUE = "#3867D6"
MUTED = "#718096"
WHITE = "#FFFFFF"
GREEN = "#16865B"
RED = "#C53B4B"

class TaskDialog(tk.Toplevel):
    def __init__(self, parent, title="Add task", task=None):
        super().__init__(parent)
        self.result = None
        self.title(title)
        self.configure(bg=WHITE)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        task = task or {}
        wrap = ttk.Frame(self, padding=22)
        wrap.pack(fill="both", expand=True)
        ttk.Label(wrap, text=title, style="DialogTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0,16))
        ttk.Label(wrap, text="Task title *").grid(row=1, column=0, sticky="w", pady=6)
        self.title_var = tk.StringVar(value=task.get("title", ""))
        self.title_entry = ttk.Entry(wrap, textvariable=self.title_var, width=42)
        self.title_entry.grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Label(wrap, text="Description").grid(row=2, column=0, sticky="nw", pady=6)
        self.desc = tk.Text(wrap, width=32, height=4, font=("Segoe UI", 10), relief="solid", bd=1)
        self.desc.grid(row=2, column=1, sticky="ew", pady=6)
        self.desc.insert("1.0", task.get("description", ""))
        ttk.Label(wrap, text="Priority").grid(row=3, column=0, sticky="w", pady=6)
        self.priority = tk.StringVar(value=task.get("priority", "Medium"))
        ttk.Combobox(wrap, textvariable=self.priority, values=["Low","Medium","High"], state="readonly", width=39).grid(row=3,column=1,sticky="ew",pady=6)
        ttk.Label(wrap, text="Deadline (YYYY-MM-DD)").grid(row=4, column=0, sticky="w", pady=6)
        self.due = tk.StringVar(value=task.get("due_date", ""))
        ttk.Entry(wrap, textvariable=self.due).grid(row=4,column=1,sticky="ew",pady=6)
        self.error = ttk.Label(wrap, text="", foreground=RED)
        self.error.grid(row=5,column=0,columnspan=2,sticky="w",pady=(4,8))
        buttons = ttk.Frame(wrap)
        buttons.grid(row=6,column=0,columnspan=2,sticky="e",pady=(8,0))
        ttk.Button(buttons,text="Cancel",command=self.destroy).pack(side="right",padx=(8,0))
        ttk.Button(buttons,text="Save task",style="Accent.TButton",command=self.save).pack(side="right")
        wrap.columnconfigure(1,weight=1)
        self.title_entry.focus_set()
        self.bind("<Return>", lambda e: self.save())

    def save(self):
        title = self.title_var.get().strip()
        due = self.due.get().strip()
        if not title:
            self.error.config(text="Please enter a task title.")
            self.title_entry.focus_set()
            return
        if due:
            try:
                datetime.strptime(due, "%Y-%m-%d")
            except ValueError:
                self.error.config(text="Use a valid date in YYYY-MM-DD format.")
                return
        self.result = {
            "title": title,
            "description": self.desc.get("1.0","end").strip(),
            "priority": self.priority.get(),
            "due_date": due
        }
        self.destroy()


class TaskFlowApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("TaskFlow - To-Do Manager")
        self.root.geometry("1120x760")
        self.root.minsize(850, 600)
        self.root.configure(bg=BG)
        self.db = TaskDatabase()
        self.selected_id = None
        self.setup_style()
        self.build_menu()
        self.build_ui()
        self.refresh()
        self.root.bind("<Control-n>", lambda e: self.add_task())
        self.root.bind("<Control-e>", lambda e: self.edit_task())
        self.root.bind("<Delete>", lambda e: self.delete_task())
        self.root.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.root.after(1200, self.check_reminders)

    def setup_style(self):
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("White.TFrame", background=WHITE)
        style.configure("Title.TLabel", background=BG, foreground=NAVY, font=("Segoe UI", 28, "bold"))
        style.configure("Sub.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 11))
        style.configure("CardNum.TLabel", background=WHITE, foreground=NAVY, font=("Segoe UI", 23, "bold"))
        style.configure("CardCap.TLabel", background=WHITE, foreground=MUTED, font=("Segoe UI", 9, "bold"))
        style.configure("DialogTitle.TLabel", background=WHITE, foreground=NAVY, font=("Segoe UI", 17, "bold"))
        style.configure("Accent.TButton", background=BLUE, foreground="white", padding=(14,9), borderwidth=0)
        style.map("Accent.TButton", background=[("active","#2854B8")])
        style.configure("Treeview", rowheight=36, background=WHITE, fieldbackground=WHITE, foreground=NAVY, borderwidth=0, font=("Segoe UI",10))
        style.configure("Treeview.Heading", background="#EAF0FB", foreground=NAVY, font=("Segoe UI",9,"bold"), padding=9)
        style.map("Treeview", background=[("selected","#DCE7FF")], foreground=[("selected",NAVY)])

    def build_menu(self):
        menu = tk.Menu(self.root)
        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Add task    Ctrl+N", command=self.add_task)
        file_menu.add_command(label="Export tasks to CSV", command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.destroy)
        task_menu = tk.Menu(menu, tearoff=0)
        task_menu.add_command(label="Edit selected    Ctrl+E", command=self.edit_task)
        task_menu.add_command(label="Delete selected    Del", command=self.delete_task)
        task_menu.add_command(label="Mark complete", command=lambda: self.mark_selected(True))
        task_menu.add_command(label="Mark active", command=lambda: self.mark_selected(False))
        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="About TaskFlow", command=lambda: messagebox.showinfo("About","TaskFlow To-Do Manager\nA simple offline task organizer."))
        menu.add_cascade(label="File", menu=file_menu)
        menu.add_cascade(label="Tasks", menu=task_menu)
        menu.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menu)

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=(30,24))
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        titlebox = ttk.Frame(header)
        titlebox.pack(side="left", fill="x", expand=True)
        ttk.Label(titlebox,text="TaskFlow",style="Title.TLabel").pack(anchor="w")
        ttk.Label(titlebox,text="Your tasks, organized and under control.",style="Sub.TLabel").pack(anchor="w",pady=(3,0))
        ttk.Button(header,text="+  Add new task",style="Accent.TButton",command=self.add_task).pack(side="right",anchor="center")
        cards = ttk.Frame(outer)
        cards.pack(fill="x",pady=(24,20))
        self.total_var=tk.StringVar(value="0"); self.active_var=tk.StringVar(value="0"); self.done_var=tk.StringVar(value="0")
        self.card(cards,"TOTAL TASKS",self.total_var).pack(side="left",fill="x",expand=True,padx=(0,10))
        self.card(cards,"ACTIVE",self.active_var).pack(side="left",fill="x",expand=True,padx=5)
        self.card(cards,"COMPLETED",self.done_var).pack(side="left",fill="x",expand=True,padx=(10,0))
        panel=ttk.Frame(outer,style="White.TFrame",padding=18)
        panel.pack(fill="both",expand=True)
        toolbar=ttk.Frame(panel,style="White.TFrame")
        toolbar.pack(fill="x",pady=(0,14))
        ttk.Label(toolbar,text="My tasks",font=("Segoe UI",15,"bold"),foreground=NAVY,background=WHITE).pack(side="left")
        self.search_var=tk.StringVar()
        self.search_entry=ttk.Entry(toolbar,textvariable=self.search_var,width=24)
        self.search_entry.pack(side="left",padx=(20,8))
        self.search_entry.insert(0,"")
        self.search_var.trace_add("write",lambda *_:self.refresh())
        ttk.Label(toolbar,text="Status",background=WHITE,foreground=MUTED).pack(side="left",padx=(8,5))
        self.status_var=tk.StringVar(value="All")
        status=ttk.Combobox(toolbar,textvariable=self.status_var,values=["All","Active","Completed"],state="readonly",width=11)
        status.pack(side="left")
        status.bind("<<ComboboxSelected>>",lambda e:self.refresh())
        ttk.Label(toolbar,text="Priority",background=WHITE,foreground=MUTED).pack(side="left",padx=(12,5))
        self.priority_var=tk.StringVar(value="All")
        priority=ttk.Combobox(toolbar,textvariable=self.priority_var,values=["All","High","Medium","Low"],state="readonly",width=10)
        priority.pack(side="left")
        priority.bind("<<ComboboxSelected>>",lambda e:self.refresh())
        ttk.Button(toolbar,text="Reset",command=self.reset_filters).pack(side="right")
        tablewrap=ttk.Frame(panel,style="White.TFrame")
        tablewrap.pack(fill="both",expand=True)
        cols=("title","priority","due","status")
        self.tree=ttk.Treeview(tablewrap,columns=cols,show="headings",selectmode="browse")
        self.tree.heading("title",text="TASK")
        self.tree.heading("priority",text="PRIORITY")
        self.tree.heading("due",text="DEADLINE")
        self.tree.heading("status",text="STATUS")
        self.tree.column("title",width=480,anchor="w")
        self.tree.column("priority",width=120,anchor="center")
        self.tree.column("due",width=150,anchor="center")
        self.tree.column("status",width=130,anchor="center")
        scroll=ttk.Scrollbar(tablewrap,orient="vertical",command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left",fill="both",expand=True)
        scroll.pack(side="right",fill="y")
        self.tree.tag_configure("completed",foreground="#8492A6")
        self.tree.tag_configure("overdue",foreground=RED)
        self.tree.bind("<Double-1>",lambda e:self.edit_task())
        actions=ttk.Frame(panel,style="White.TFrame")
        actions.pack(fill="x",pady=(14,0))
        ttk.Button(actions,text="Edit",command=self.edit_task).pack(side="left")
        ttk.Button(actions,text="Delete",command=self.delete_task).pack(side="left",padx=8)
        ttk.Button(actions,text="Mark complete",command=lambda:self.mark_selected(True)).pack(side="left")
        ttk.Button(actions,text="Reopen task",command=lambda:self.mark_selected(False)).pack(side="left",padx=8)
        ttk.Button(actions,text="Export CSV",command=self.export_csv).pack(side="right")
        self.footer=tk.StringVar(value="Ready")
        ttk.Label(outer,textvariable=self.footer,style="Sub.TLabel").pack(anchor="w",pady=(12,0))

    def card(self,parent,caption,var):
        f=ttk.Frame(parent,style="White.TFrame",padding=(18,14))
        ttk.Label(f,text=caption,style="CardCap.TLabel").pack(anchor="w")
        ttk.Label(f,textvariable=var,style="CardNum.TLabel").pack(anchor="w",pady=(5,0))
        return f

    def refresh(self):
        if not hasattr(self,"tree"): return
        for item in self.tree.get_children(): self.tree.delete(item)
        rows=self.db.all(self.search_var.get() if hasattr(self,"search_var") else "",
                         self.status_var.get() if hasattr(self,"status_var") else "All",
                         self.priority_var.get() if hasattr(self,"priority_var") else "All")
        today=date.today().isoformat()
        for row in rows:
            status="Completed" if row["completed"] else "Active"
            tags=[]
            if row["completed"]: tags.append("completed")
            elif row["due_date"] and row["due_date"] < today: tags.append("overdue")
            self.tree.insert("", "end", iid=str(row["id"]), values=(row["title"],row["priority"],row["due_date"] or "—",status),tags=tuple(tags))
        counts=self.db.counts()
        self.total_var.set(str(counts["total"])); self.active_var.set(str(counts["active"])); self.done_var.set(str(counts["completed"]))
        self.footer.set(f"Showing {len(rows)} task(s)  •  Stored locally on this computer")

    def reset_filters(self):
        self.search_var.set(""); self.status_var.set("All"); self.priority_var.set("All"); self.refresh()

    def selected_task(self):
        sel=self.tree.selection()
        if not sel:
            messagebox.showwarning("Select a task","Please select a task first.")
            return None
        task_id=int(sel[0])
        with self.db.connect() as con:
            row=con.execute("SELECT * FROM tasks WHERE id=?",(task_id,)).fetchone()
        return dict(row) if row else None

    def add_task(self):
        dlg=TaskDialog(self.root,"Add a new task")
        self.root.wait_window(dlg)
        if dlg.result:
            self.db.add(**dlg.result); self.refresh(); self.footer.set("Task added successfully.")

    def edit_task(self):
        task=self.selected_task()
        if not task:return
        dlg=TaskDialog(self.root,"Edit task",task)
        self.root.wait_window(dlg)
        if dlg.result:
            self.db.update(task["id"],**dlg.result); self.refresh(); self.footer.set("Task updated successfully.")

    def delete_task(self):
        task=self.selected_task()
        if not task:return
        if messagebox.askyesno("Delete task",f"Delete “{task['title']}” permanently?"):
            self.db.delete(task["id"]); self.refresh(); self.footer.set("Task deleted.")

    def mark_selected(self,completed):
        task=self.selected_task()
        if not task:return
        self.db.set_completed(task["id"],completed); self.refresh()
        self.footer.set("Task marked completed." if completed else "Task reopened.")

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")],initialfile="taskflow_tasks.csv")
        if not path:return
        rows=self.db.all()
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            writer=csv.writer(f)
            writer.writerow(["ID","Title","Description","Priority","Deadline","Completed","Created"])
            for r in rows:
                writer.writerow([r["id"],r["title"],r["description"],r["priority"],r["due_date"],"Yes" if r["completed"] else "No",r["created_at"]])
        messagebox.showinfo("Export complete",f"Tasks exported to:\n{path}")

    def check_reminders(self):
        due=self.db.due_soon()
        if due:
            titles="\n".join(f"• {r['title']} — {r['due_date']}" for r in due[:8])
            messagebox.showwarning("Deadline reminder","These active tasks are due today or overdue:\n\n"+titles)
        self.root.after(60*60*1000,self.check_reminders)

    def run(self):
        self.root.mainloop()

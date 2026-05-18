import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os
import csv
from database import Database

print("ATTENDANCE FILE LOADED ✅")


class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Attendance System")

        self.db = Database()

        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        self.show_home_frame()

    # ---------------- HOME ----------------
    def show_home_frame(self):
        self.clear_main_frame()

        tk.Label(self.main_frame, text="Student Attendance System",
                 font=("Arial", 20, "bold")).pack(pady=20)

        tk.Button(self.main_frame, text="Register Student",
                  command=self.show_registration_window).pack(pady=10)

        tk.Button(self.main_frame, text="View Students",
                  command=self.show_students_frame).pack(pady=10)

        tk.Button(self.main_frame, text="Mark Attendance",
                  command=self.mark_attendance_screen).pack(pady=10)

    # ---------------- REGISTER ----------------
    def show_registration_window(self):
        self.clear_main_frame()

        tk.Label(self.main_frame, text="Register Student",
                 font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(self.main_frame, text="Name").pack()
        self.name_entry = tk.Entry(self.main_frame)
        self.name_entry.pack()

        tk.Label(self.main_frame, text="Student ID").pack()
        self.student_id_entry = tk.Entry(self.main_frame)
        self.student_id_entry.pack()

        tk.Label(self.main_frame, text="Class").pack()
        self.class_entry = tk.Entry(self.main_frame)
        self.class_entry.pack()

        # ✅ BUTTON (CLEARLY VISIBLE)
        tk.Button(self.main_frame, text="Register Student",
                  command=self.register_student,
                  bg="green", fg="white",
                  width=20).pack(pady=20)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home_frame).pack()

    def register_student(self):
        name = self.name_entry.get()
        student_id = self.student_id_entry.get()
        student_class = self.class_entry.get()

        if not name or not student_id:
            messagebox.showerror("Error", "Fill all fields")
            return

        if self.db.add_student(name, student_id, "", student_class):
            messagebox.showinfo("Success", "Student Registered ✅")
            self.show_home_frame()
        else:
            messagebox.showerror("Error", "Student already exists")

    # ---------------- VIEW ----------------
    def show_students_frame(self):
        self.clear_main_frame()

        tree = ttk.Treeview(self.main_frame,
                            columns=("ID", "Name", "Class"),
                            show="headings")

        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Class", text="Class")

        tree.pack(fill="both", expand=True)

        for s in self.db.get_all_students():
            tree.insert("", tk.END, values=(s[2], s[1], s[4]))

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home_frame).pack(pady=10)

    # ---------------- ATTENDANCE ----------------
    def mark_attendance_screen(self):
        self.clear_main_frame()

        tk.Label(self.main_frame, text="Mark Attendance",
                 font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(self.main_frame, text="Student ID").pack()
        self.att_id_entry = tk.Entry(self.main_frame)
        self.att_id_entry.pack()

        tk.Label(self.main_frame, text="Name").pack()
        self.att_name_entry = tk.Entry(self.main_frame)
        self.att_name_entry.pack()

        tk.Button(self.main_frame, text="Submit Attendance",
                  command=self.save_attendance).pack(pady=15)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home_frame).pack()

    def save_attendance(self):
        student_id = self.att_id_entry.get()
        name = self.att_name_entry.get()

        if not student_id or not name:
            messagebox.showerror("Error", "Fill all fields")
            return

        os.makedirs("data", exist_ok=True)

        file_path = "data/attendance.csv"

        now = datetime.now()

        with open(file_path, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                student_id,
                name,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S")
            ])

        messagebox.showinfo("Success", "Attendance Marked ✅")

    # ---------------- UTIL ----------------
    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
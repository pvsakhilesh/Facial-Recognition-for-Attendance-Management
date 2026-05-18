import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
import os
import csv
from datetime import datetime
import numpy as np


class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Attendance System")
        self.root.geometry("1000x600")

        self.video_capture = None
        self.captured_face = None

        os.makedirs("faces", exist_ok=True)
        os.makedirs("data", exist_ok=True)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill="both", expand=True)

        self.show_home()

    # ---------------- HOME ----------------
    def show_home(self):
        self.clear_frame()

        tk.Label(self.main_frame, text="Student Attendance System",
                 font=("Arial", 22, "bold")).pack(pady=30)

        tk.Button(self.main_frame, text="Register Student",
                  width=25, command=self.show_register).pack(pady=10)

        tk.Button(self.main_frame, text="Mark Attendance",
                  width=25, command=self.show_attendance).pack(pady=10)

        tk.Button(self.main_frame, text="View Students",
                  width=25, command=self.show_students).pack(pady=10)

        tk.Button(self.main_frame, text="View Reports",
                  width=25, command=self.show_reports).pack(pady=10)

    # ---------------- CAMERA ----------------
    def start_camera(self):
        self.video_capture = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.update_video()

    def update_video(self):
        if self.video_capture:
            ret, frame = self.video_capture.read()
            if ret:
                frame = cv2.resize(frame, (400, 300))
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                img = ImageTk.PhotoImage(Image.fromarray(frame))
                self.video_label.configure(image=img)
                self.video_label.image = img

        self.video_label.after(10, self.update_video)

    # ---------------- REGISTER ----------------
    def show_register(self):
        self.clear_frame()

        tk.Label(self.main_frame, text="Register Student",
                 font=("Arial", 16)).pack(pady=10)

        self.name_entry = tk.Entry(self.main_frame)
        self.name_entry.pack(pady=5)
        self.name_entry.insert(0, "Name")

        self.id_entry = tk.Entry(self.main_frame)
        self.id_entry.pack(pady=5)
        self.id_entry.insert(0, "Student ID")

        self.class_entry = tk.Entry(self.main_frame)
        self.class_entry.pack(pady=5)
        self.class_entry.insert(0, "Class")

        self.video_label = tk.Label(self.main_frame)
        self.video_label.pack(pady=10)

        tk.Button(self.main_frame, text="Capture Face",
                  command=self.capture_face).pack(pady=5)

        self.register_btn = tk.Button(self.main_frame, text="Register",
                                     state="disabled",
                                     command=self.register_student)
        self.register_btn.pack(pady=5)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home).pack(pady=10)

        self.start_camera()

    def capture_face(self):
        ret, frame = self.video_capture.read()
        if not ret:
            messagebox.showerror("Error", "Camera error")
            return

        self.captured_face = frame
        messagebox.showinfo("Success", "Face Captured")
        self.register_btn.config(state="normal")

    def register_student(self):
        name = self.name_entry.get()
        student_id = self.id_entry.get()
        student_class = self.class_entry.get()

        if not name or not student_id:
            messagebox.showerror("Error", "Fill details")
            return

        path = f"faces/{student_id}.jpg"
        cv2.imwrite(path, self.captured_face)

        with open("data/students.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([student_id, name, student_class])

        messagebox.showinfo("Success", "Student Registered")
        self.show_home()

    # ---------------- ATTENDANCE ----------------
    def show_attendance(self):
        self.clear_frame()

        tk.Label(self.main_frame, text="Mark Attendance",
                 font=("Arial", 16)).pack(pady=10)

        tk.Label(self.main_frame, text="Enter Date (YYYY-MM-DD)").pack()
        self.date_entry = tk.Entry(self.main_frame)
        self.date_entry.pack(pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        self.video_label = tk.Label(self.main_frame)
        self.video_label.pack(pady=10)

        tk.Button(self.main_frame, text="Capture & Mark",
                  command=self.mark_attendance).pack(pady=10)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home).pack()

        self.start_camera()

    def mark_attendance(self):
        ret, frame = self.video_capture.read()

        if not ret:
            messagebox.showerror("Error", "Camera error")
            return

        selected_date = self.date_entry.get()

        if not selected_date:
            messagebox.showerror("Error", "Enter date")
            return

        if not os.listdir("faces"):
            messagebox.showerror("Error", "No registered students")
            return

        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray_frame = cv2.resize(gray_frame, (200, 200))

        best_match_id = None
        min_diff = float("inf")

        for file in os.listdir("faces"):
            path = os.path.join("faces", file)

            stored_img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if stored_img is None:
                continue

            stored_img = cv2.resize(stored_img, (200, 200))

            diff = cv2.absdiff(stored_img, gray_frame)
            score = np.mean(diff)

            if score < min_diff:
                min_diff = score
                best_match_id = file.split(".")[0]

        # 🔥 STRICT THRESHOLD
        THRESHOLD = 35

        if best_match_id is None or min_diff > THRESHOLD:
            messagebox.showerror("Error", "Face not recognized (Not Registered)")
            return

        # ✅ Verify student exists in database
        student_name = None
        if os.path.exists("data/students.csv"):
            with open("data/students.csv") as f:
                reader = csv.reader(f)
                for row in reader:
                    if row[0] == best_match_id:
                        student_name = row[1]
                        break

        if student_name is None:
            messagebox.showerror("Error", "Student not registered in database")
            return

        # ✅ Prevent duplicate attendance
        if os.path.exists("data/attendance.csv"):
            with open("data/attendance.csv") as f:
                reader = csv.reader(f)
                for row in reader:
                    if row[0] == best_match_id and row[1] == selected_date:
                        messagebox.showinfo("Info", "Already marked today")
                        return

        now_time = datetime.now().strftime("%H:%M:%S")

        with open("data/attendance.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([best_match_id, selected_date, now_time])

        messagebox.showinfo("Success",
                            f"{student_name} marked present")

    # ---------------- VIEW STUDENTS ----------------
    def show_students(self):
        self.clear_frame()

        tk.Label(self.main_frame, text="Registered Students",
                 font=("Arial", 16)).pack(pady=10)

        tree = ttk.Treeview(self.main_frame,
                            columns=("ID", "Name", "Class"),
                            show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Name", text="Name")
        tree.heading("Class", text="Class")

        tree.pack(fill="both", expand=True)

        if os.path.exists("data/students.csv"):
            with open("data/students.csv") as f:
                reader = csv.reader(f)
                for row in reader:
                    tree.insert("", tk.END, values=row)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home).pack(pady=10)

    # ---------------- VIEW REPORTS ----------------
    def show_reports(self):
        self.clear_frame()

        tk.Label(self.main_frame, text="Attendance Reports",
                 font=("Arial", 16)).pack(pady=10)

        tree = ttk.Treeview(self.main_frame,
                            columns=("ID", "Date", "Time"),
                            show="headings")
        tree.heading("ID", text="Student ID")
        tree.heading("Date", text="Date")
        tree.heading("Time", text="Time")

        tree.pack(fill="both", expand=True)

        if os.path.exists("data/attendance.csv"):
            with open("data/attendance.csv") as f:
                reader = csv.reader(f)
                for row in reader:
                    tree.insert("", tk.END, values=row)

        tk.Button(self.main_frame, text="Back",
                  command=self.show_home).pack(pady=10)

    # ---------------- CLEAN ----------------
    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        if self.video_capture:
            self.video_capture.release()
            self.video_capture = None


# ---------------- RUN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.mainloop()
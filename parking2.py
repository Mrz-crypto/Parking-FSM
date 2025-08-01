import tkinter as tk
from tkinter import messagebox, ttk
import bcrypt

# Sample user data with bcrypt hash
USERS = {
    "admin": bcrypt.hashpw(b"admin123", bcrypt.gensalt())
}

# FSM Class
class ParkingSlot:
    def __init__(self, slot_id):
        self.slot_id = slot_id
        self.state = "Available"

    def update_state(self, event):
        if self.state == "Available" and event == "car_arrived":
            self.state = "Occupied"
        elif self.state == "Occupied" and event == "car_left":
            self.state = "Available"
        return self.state

# Login Window
def login_window():
    def verify_login():
        username = entry_user.get()
        password = entry_pass.get().encode("utf-8")

        if username in USERS and bcrypt.checkpw(password, USERS[username]):
            login.destroy()
            launch_parking_ui()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")

    login = tk.Tk()
    login.title("Smart Parking Login")
    login.geometry("300x200")
    login.configure(bg="#f0f2f5")

    tk.Label(login, text="Username", font=("Arial", 11), bg="#f0f2f5").pack(pady=(20, 5))
    entry_user = tk.Entry(login, width=25)
    entry_user.pack()

    tk.Label(login, text="Password", font=("Arial", 11), bg="#f0f2f5").pack(pady=(10, 5))
    entry_pass = tk.Entry(login, width=25, show="*")
    entry_pass.pack()

    ttk.Button(login, text="Login", command=verify_login).pack(pady=20)
    login.mainloop()

# Main Parking UI
def launch_parking_ui():
    root = tk.Tk()
    root.title("Smart Parking FSM System")
    root.geometry("600x400")
    root.configure(bg="#f7f9fc")

    slots = [ParkingSlot(i) for i in range(1, 6)]
    slot_labels = []
    status_var = tk.StringVar()
    status_var.set("System ready. Waiting for action...")

    # Top Title
    tk.Label(root, text="Smart Parking Dashboard", font=("Helvetica", 16, "bold"), bg="#f7f9fc", fg="#333").pack(pady=10)

    frame = tk.Frame(root, bg="#f7f9fc")
    frame.pack()

    def update_display():
        for i, label in enumerate(slot_labels):
            state = slots[i].state
            label.config(text=f"Slot {slots[i].slot_id}: {state}",
                         bg="#7CFC00" if state == "Available" else "#FF6347")

    def car_arrived(index):
        slots[index].update_state("car_arrived")
        status_var.set(f"Car arrived at slot {slots[index].slot_id}")
        update_display()

    def car_left(index):
        slots[index].update_state("car_left")
        status_var.set(f"Car left from slot {slots[index].slot_id}")
        update_display()

    # Create slots grid
    for i in range(len(slots)):
        row_frame = tk.Frame(frame, bg="#f7f9fc")
        row_frame.grid(row=i, column=0, pady=8, padx=10)

        label = tk.Label(row_frame, text=f"Slot {slots[i].slot_id}: Available", width=25,
                         font=("Arial", 11), bg="#7CFC00", fg="black", relief="groove", bd=2)
        label.pack(side=tk.LEFT, padx=5)
        slot_labels.append(label)

        ttk.Button(row_frame, text="Arrived", width=10, command=lambda idx=i: car_arrived(idx)).pack(side=tk.LEFT, padx=5)
        ttk.Button(row_frame, text="Left", width=10, command=lambda idx=i: car_left(idx)).pack(side=tk.LEFT, padx=5)

    # Status bar
    status_frame = tk.Frame(root, bg="#f7f9fc")
    status_frame.pack(fill="x", side="bottom", pady=10)
    status_label = tk.Label(status_frame, textvariable=status_var, font=("Arial", 10), bg="#f7f9fc", fg="#555")
    status_label.pack()

    root.mainloop()

# Start
if __name__ == "__main__":
    login_window()

import tkinter as tk
from tkinter import messagebox
import pyodbc

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Update this connection string according to your MS SQL setup.
CONNECTION_STRING = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=localhost\\SQLEXPRESS;"
    "Database=CoffeeDB;"
    "Trusted_Connection=yes;"
)

# ==========================================
# 2. REFACTORING: CLEAN DATA STRUCTURE
# ==========================================
# order_data dictionary to pass info cleanly between frames
order_data = {
    "user_id": None,
    "user_name": "",
    "email": "",
    "phone": "",
    "drink_name": "",
    "base_price": 0.0,
    "size": "Small",
    "temperature": "Hot",
    "total_price": 0.0
}

# Pricing Reference Dictionary
PRICES = {
    "drinks": {
        "Espresso": 3.00,
        "Latte": 4.50,
        "Cappuccino": 4.00
    },
    "sizes": {
        "Small": 0.00,
        "Medium": 1.00,
        "Large": 2.00
    }
}

# ==========================================
# 3. DATABASE FUNCTIONS (WITH EXCEPTION HANDLING)
# ==========================================
def insert_user_data(name, email, phone):
    """Inserts user/guest data into MS SQL Database and returns the UserID."""
    try:
        # Timeout set so the app doesn't freeze forever if SQL is offline
        conn = pyodbc.connect(CONNECTION_STRING, timeout=3)
        cursor = conn.cursor()
        
        # Auto-create table if it doesn't exist
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Users' and xtype='U')
            CREATE TABLE Users (
                UserID INT IDENTITY(1,1) PRIMARY KEY,
                Name VARCHAR(100),
                Email VARCHAR(100),
                Phone VARCHAR(20)
            )
        """)
        
        # Insert user and retrieve the generated UserID using OUTPUT
        query = "INSERT INTO Users (Name, Email, Phone) OUTPUT INSERTED.UserID VALUES (?, ?, ?)"
        cursor.execute(query, (name, email, phone))
        user_id = cursor.fetchone()[0]
        
        conn.commit()
        conn.close()
        return user_id
    except pyodbc.Error as e:
        print(f"[Database Error] insert_user_data: {e}")
        return None
    except Exception as e:
        print(f"[Unexpected Error] insert_user_data: {e}")
        return None

def insert_order_data(user_id, drink, size, temp, price):
    """Inserts final order details into MS SQL Database."""
    try:
        conn = pyodbc.connect(CONNECTION_STRING, timeout=3)
        cursor = conn.cursor()
        
        # Auto-create table if it doesn't exist
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Orders' and xtype='U')
            CREATE TABLE Orders (
                OrderID INT IDENTITY(1,1) PRIMARY KEY,
                UserID INT,
                DrinkName VARCHAR(50),
                Size VARCHAR(20),
                Temperature VARCHAR(20),
                TotalPrice DECIMAL(10, 2)
            )
        """)
        
        query = "INSERT INTO Orders (UserID, DrinkName, Size, Temperature, TotalPrice) VALUES (?, ?, ?, ?, ?)"
        cursor.execute(query, (user_id, drink, size, temp, price))
        
        conn.commit()
        conn.close()
        return True
    except pyodbc.Error as e:
        print(f"[Database Error] insert_order_data: {e}")
        return False
    except Exception as e:
        print(f"[Unexpected Error] insert_order_data: {e}")
        return False

# ==========================================
# 4. UNIT TESTING
# ==========================================
def calculate_total_price(base_price, size):
    """Calculates final price based on drink and size modifier."""
    size_modifier = PRICES["sizes"].get(size, 0.0)
    return base_price + size_modifier

def run_unit_tests():
    """Simple unit tests to verify price logic before launching."""
    print("Running Unit Tests...")
    try:
        assert calculate_total_price(3.00, "Small") == 3.00, "Test 1 Failed"
        assert calculate_total_price(4.50, "Large") == 6.50, "Test 2 Failed"
        assert calculate_total_price(4.00, "Medium") == 5.00, "Test 3 Failed"
        print("✓ Unit Tests Passed: Price calculations are perfectly accurate.\n")
    except AssertionError as ae:
        print(f"✗ Unit Test Failed: {ae}\n")

# ==========================================
# 5. GUI ARCHITECTURE (FRAME-SWITCHING)
# ==========================================
class AppController(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Anti-Gravity Coffee Kiosk")
        self.geometry("500x650")
        self.configure(bg="#f4f1ea")
        
        # The container stacks frames on top of each other
        container = tk.Frame(self, bg="#f4f1ea")
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        # Initialize all pages and place them in the container
        for F in (LoginPage, MenuPage, CustomizationPage, ReceiptPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Show the first page
        self.show_frame("LoginPage")

    def show_frame(self, page_name):
        """Raises the designated frame to the top."""
        frame = self.frames[page_name]
        frame.tkraise()
        # Trigger dynamic UI updates if the frame has an update_ui method
        if hasattr(frame, "update_ui"):
            frame.update_ui()


# --- PAGE 1: LOGIN / GUEST INFO ---
class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f4f1ea")
        self.controller = controller

        tk.Label(self, text="Welcome to Anti-Gravity Coffee", font=("Helvetica", 18, "bold"), bg="#f4f1ea", fg="#333").pack(pady=40)
        tk.Label(self, text="Please enter your details to begin:", font=("Helvetica", 12), bg="#f4f1ea").pack(pady=10)

        form_frame = tk.Frame(self, bg="#f4f1ea")
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="Name / Guest:", font=("Helvetica", 12), bg="#f4f1ea").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.name_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=25)
        self.name_entry.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Email (Opt):", font=("Helvetica", 12), bg="#f4f1ea").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.email_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=25)
        self.email_entry.grid(row=1, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Phone (Opt):", font=("Helvetica", 12), bg="#f4f1ea").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.phone_entry = tk.Entry(form_frame, font=("Helvetica", 12), width=25)
        self.phone_entry.grid(row=2, column=1, padx=10, pady=10)

        tk.Button(self, text="Start Order", font=("Helvetica", 14, "bold"), bg="#4CAF50", fg="white", 
                  command=self.process_login, width=15).pack(pady=30)

    def process_login(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not name:
            messagebox.showerror("Error", "Please enter at least a Name or Guest Name.")
            return

        # Attempt to insert user into the DB
        user_id = insert_user_data(name, email, phone)
        
        # Fallback handling if DB is not configured correctly yet
        if user_id is None:
            messagebox.showwarning("Database Not Found", "Could not connect to MS SQL.\nContinuing in Offline/Demo Mode.")
            user_id = -1 

        # Store in shared dictionary
        order_data["user_id"] = user_id
        order_data["user_name"] = name
        order_data["email"] = email
        order_data["phone"] = phone

        self.controller.show_frame("MenuPage")


# --- PAGE 2: MENU ---
class MenuPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f4f1ea")
        self.controller = controller

        tk.Label(self, text="Our Menu", font=("Helvetica", 20, "bold"), bg="#f4f1ea", fg="#333").pack(pady=30)
        tk.Label(self, text="Select your base drink:", font=("Helvetica", 14), bg="#f4f1ea").pack(pady=10)

        # Generate Buttons Dynamically from the Dictionary
        for drink, price in PRICES["drinks"].items():
            btn_text = f"{drink} - ${price:.2f}"
            btn = tk.Button(self, text=btn_text, font=("Helvetica", 14), width=20, bg="#6D4C41", fg="white",
                            command=lambda d=drink, p=price: self.select_drink(d, p))
            btn.pack(pady=15)
            
    def select_drink(self, drink_name, base_price):
        order_data["drink_name"] = drink_name
        order_data["base_price"] = base_price
        self.controller.show_frame("CustomizationPage")


# --- PAGE 3: CUSTOMIZATION ---
class CustomizationPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f4f1ea")
        self.controller = controller

        self.title_label = tk.Label(self, text="Customize Drink", font=("Helvetica", 18, "bold"), bg="#f4f1ea", fg="#333")
        self.title_label.pack(pady=30)

        self.size_var = tk.StringVar(value="Small")
        self.temp_var = tk.StringVar(value="Hot")

        # Size Selection
        size_frame = tk.LabelFrame(self, text="Select Size", font=("Helvetica", 12, "bold"), bg="#f4f1ea", padx=20, pady=10)
        size_frame.pack(pady=10, fill="x", padx=50)
        
        tk.Radiobutton(size_frame, text="Small (+$0.00)", variable=self.size_var, value="Small", font=("Helvetica", 12), bg="#f4f1ea").pack(anchor="w")
        tk.Radiobutton(size_frame, text="Medium (+$1.00)", variable=self.size_var, value="Medium", font=("Helvetica", 12), bg="#f4f1ea").pack(anchor="w")
        tk.Radiobutton(size_frame, text="Large (+$2.00)", variable=self.size_var, value="Large", font=("Helvetica", 12), bg="#f4f1ea").pack(anchor="w")

        # Temperature Selection
        temp_frame = tk.LabelFrame(self, text="Select Temperature", font=("Helvetica", 12, "bold"), bg="#f4f1ea", padx=20, pady=10)
        temp_frame.pack(pady=10, fill="x", padx=50)
        
        tk.Radiobutton(temp_frame, text="Hot", variable=self.temp_var, value="Hot", font=("Helvetica", 12), bg="#f4f1ea").pack(anchor="w")
        tk.Radiobutton(temp_frame, text="Iced", variable=self.temp_var, value="Iced", font=("Helvetica", 12), bg="#f4f1ea").pack(anchor="w")

        tk.Button(self, text="Review Order", font=("Helvetica", 14, "bold"), bg="#2196F3", fg="white", 
                  command=self.finalize_customization, width=15).pack(pady=30)
        tk.Button(self, text="Back", font=("Helvetica", 10), command=lambda: self.controller.show_frame("MenuPage")).pack()

    def update_ui(self):
        """Called automatically when frame is raised to update dynamic labels"""
        drink = order_data["drink_name"]
        self.title_label.config(text=f"Customize Your {drink}")
        
    def finalize_customization(self):
        order_data["size"] = self.size_var.get()
        order_data["temperature"] = self.temp_var.get()
        # Trigger logic tested by Unit Test
        order_data["total_price"] = calculate_total_price(order_data["base_price"], order_data["size"])
        
        self.controller.show_frame("ReceiptPage")


# --- PAGE 4: RECEIPT ---
class ReceiptPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f4f1ea")
        self.controller = controller

        tk.Label(self, text="Order Summary", font=("Helvetica", 20, "bold"), bg="#f4f1ea", fg="#333").pack(pady=20)
        
        # Disabled text box to hold the generated receipt
        self.receipt_text = tk.Text(self, height=12, width=40, font=("Courier", 12), bg="white", state="disabled")
        self.receipt_text.pack(pady=10)

        tk.Button(self, text="Confirm & Submit Order", font=("Helvetica", 14, "bold"), bg="#FF9800", fg="white", 
                  command=self.submit_order, width=25).pack(pady=20)
        
        tk.Button(self, text="Cancel / Start Over", font=("Helvetica", 12), bg="#9E9E9E", fg="white", 
                  command=self.reset_app, width=20).pack(pady=5)

    def update_ui(self):
        """Populates the receipt UI box from the global order_data dictionary"""
        self.receipt_text.config(state="normal")
        self.receipt_text.delete("1.0", tk.END)
        
        receipt_content = f"""
----------------------------------------
          ANTI-GRAVITY COFFEE
----------------------------------------
Customer : {order_data['user_name']}
Drink    : {order_data['drink_name']}
Size     : {order_data['size']}
Temp     : {order_data['temperature']}
----------------------------------------
Total    : ${order_data['total_price']:.2f}
----------------------------------------
"""
        self.receipt_text.insert(tk.END, receipt_content)
        self.receipt_text.config(state="disabled")

    def submit_order(self):
        user_id = order_data["user_id"]
        drink = order_data["drink_name"]
        size = order_data["size"]
        temp = order_data["temperature"]
        price = order_data["total_price"]

        if user_id != -1:
            success = insert_order_data(user_id, drink, size, temp, price)
            if success:
                messagebox.showinfo("Success", "Your order has been saved to the database successfully!")
            else:
                messagebox.showerror("Database Error", "Failed to save order to the database.")
        else:
            messagebox.showinfo("Demo Mode", "Order completed!\n(Running in offline demo mode, not saved to DB).")
        
        self.reset_app()

    def reset_app(self):
        # Reset the dictionary and jump to Page 1
        for key in order_data:
            if isinstance(order_data[key], str): order_data[key] = ""
            elif isinstance(order_data[key], float): order_data[key] = 0.0
            else: order_data[key] = None
        self.controller.show_frame("LoginPage")


# ==========================================
# 6. MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    # Execute the simple unit test suite first
    run_unit_tests()
    
    # Launch GUI
    app = AppController()
    app.mainloop()

import base64
import json
import urllib.request
import zlib

erd_diagram = """erDiagram
    USERS {
        int UserID PK "AUTOINCREMENT"
        string Name
        string Email "Optional"
        string Phone "Optional"
    }
    
    ORDERS {
        int OrderID PK "AUTOINCREMENT"
        int UserID FK
        string DrinkName "Espresso, Latte, Cappuccino"
        string Size "Small, Medium, Large"
        string Temperature "Hot, Iced"
        string Flavor "None, Caramel, Hazelnut, Vanilla"
        float TotalPrice
    }
    
    USERS ||--o{ ORDERS : "places"
"""

use_case_diagram = """%%{init: {"flowchart": {"curve": "linear"}}}%%
flowchart LR
    Customer([Customer])
    
    subgraph KioskSystem [Cafe Kiosk Application]
        direction TB
        UC1(Enter Guest/User Details)
        UC2(Select Base Drink)
        UC3(Customize Drink Options)
        UC4(Review Order Receipt)
        UC5(Confirm & Submit Order)
    end
    
    subgraph Database [SQLite DB]
        DB1[(Users Table)]
        DB2[(Orders Table)]
    end
    
    Customer --> UC1
    Customer --> UC2
    Customer --> UC3
    Customer --> UC4
    Customer --> UC5
    
    UC1 --> |Saves Profile| DB1
    UC5 --> |Saves Transaction| DB2
"""

system_flow_diagram = """%%{init: {"flowchart": {"curve": "linear"}}}%%
flowchart TD
    Start((App Launch)) --> P1[LoginPage]
    
    subgraph Authentication
        P1 --> Input[User enters Name, Email, Phone]
        Input --> Val{Is Name Empty?}
        Val -- Yes --> Error[Show Error Message]
        Error --> P1
        Val -- No --> DB_User[(Insert User Data)]
    end
    
    DB_User --> P2[MenuPage]
    
    subgraph Selection
        P2 --> Drink[Select Espresso, Latte, or Cappuccino]
    end
    
    Drink --> P3[CustomizationPage]
    
    subgraph Customization
        P3 --> Opt1[Select Size]
        P3 --> Opt2[Select Temperature]
        P3 --> Opt3[Select Flavor]
        Opt1 & Opt2 & Opt3 --> Calc(Calculate Total Price)
    end
    
    Calc --> P4[ReceiptPage]
    
    subgraph Finalization
        P4 --> Rev[Review Order Summary]
        Rev --> Dec{Action?}
        Dec -- Cancel/Start Over --> Reset[Reset App State]
        Dec -- Confirm --> DB_Order[(Insert Order Data)]
        DB_Order --> Success[Show Success Message]
        Success --> Reset
    end
    
    Reset --> P1
"""

def generate_kroki_png(diagram, filename):
    compressed = zlib.compress(diagram.encode('utf-8'), 9)
    b64_data = base64.urlsafe_b64encode(compressed).decode('utf-8')
    url = f"https://kroki.io/mermaid/png/{b64_data}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response, open(filename, 'wb') as out_file:
            out_file.write(response.read())
        print(f"Success: {filename}")
    except Exception as e:
        print(f"Error generating {filename}:", e)

def generate_mermaid_ink_png(diagram, filename):
    data = {
        "code": diagram,
        "mermaid": {"theme": "default"}
    }
    json_data = json.dumps(data)
    b64_data = base64.urlsafe_b64encode(json_data.encode('utf-8')).decode('utf-8')
    # Use bgColor and scale
    url = f"https://mermaid.ink/img/{b64_data}?bgColor=FFFFFF&scale=3"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response, open(filename, 'wb') as out_file:
            out_file.write(response.read())
        print(f"Success: {filename}")
        return True
    except Exception as e:
        print(f"Error generating {filename} with mermaid.ink:", e)
        return False

diagrams = [
    (erd_diagram, "ERD_Diagram.png"),
    (use_case_diagram, "Use_Case_Diagram.png"),
    (system_flow_diagram, "System_Flow_Diagram.png")
]

for diag, fname in diagrams:
    success = generate_mermaid_ink_png(diag, fname)
    if not success:
        print("Falling back to kroki.io...")
        generate_kroki_png(diag, fname)


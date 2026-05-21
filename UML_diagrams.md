# Cafe Kiosk UML Diagrams

Here are the precise UML diagrams for the Anti-Gravity Coffee application. They illustrate the Entity-Relationship Database structure, Use Cases, and the complete System Flow. I have configured the diagrams to use straight, precise arrows (not rounded) as requested.

## 1. Entity-Relationship Diagram (ERD)
This diagram illustrates the SQLite database schema and the relationship between the two tables.

```mermaid
erDiagram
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
```

## 2. Use Case Diagram
This diagram outlines the primary actions the user takes within the system and how the actions interact with the backend database.

```mermaid
%%{init: {"flowchart": {"curve": "linear"}}}%%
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
```

## 3. System Flow (Activity Diagram)
This diagram traces the precise flow of the application through the different Tkinter frame pages and decision logic.

```mermaid
%%{init: {"flowchart": {"curve": "linear"}}}%%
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
```

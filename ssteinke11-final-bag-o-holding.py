import sqlite3

# ---------------------------
# Constant - Dnd 5e defualt weight that no one pays attention to
# ---------------------------
BAG_WEIGHT_CAPACITY = 500.0 

# ---------------------------
# Database setup
# ---------------------------
conn = sqlite3.connect('bag.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    rarity TEXT,
    weight_per_item REAL NOT NULL,
    quantity INTEGER NOT NULL
)
''')
conn.commit()

# ---------------------------
# Fucntion Junction
# ---------------------------

def show_menu():
    print("\n=== Bag of Holding Inventory Manager ===")
    print("1. View all items")
    print("2. Add an item")
    print("3. Search items by name")
    print("4. Show total weight and capacity")
    print("5. Exit")

def get_all_items():
    """Return all items as a list of tuples from the database."""
    cursor.execute("SELECT id, name, rarity, weight_per_item, quantity FROM inventory ORDER BY name")
    rows = cursor.fetchall()    
    return rows

def calculate_total_weight(items_list):
    """Compute the total weight of all items: sum(weight_per_item * quantity)."""
    total = 0.0
    for (_id, _name, _rarity, w, q) in items_list:
        total += (w * q)
    return total

def view_items():
    items = get_all_items()
    if not items:
        print("\nYour bag is currently empty.")
        return

    print("\n--- Items in Bag ---")
    for (item_id, name, rarity, weight, qty) in items:
        rarity_label = rarity if rarity else "Common"
        print(f"[{item_id}] {name} (x{qty}) | {rarity_label} | {weight} lbs each")
    total_weight = calculate_total_weight(items)
    remaining = BAG_WEIGHT_CAPACITY - total_weight
    print(f"\nTotal Weight: {total_weight:.2f} lbs / {BAG_WEIGHT_CAPACITY} lbs capacity")
    print(f"Remaining Capacity: {remaining:.2f} lbs")

def add_item():
    print("\n--- Add an Item ---")
    name = input("Item name: ").strip()
    rarity = input("Rarity (optional, e.g., Common/Uncommon/Rare/Epic/Legendary): ").strip()
    weight_str = input("Weight per item (lbs): ").strip()
    qty_str = input("Quantity: ").strip()

    # Nested IF for validations
    if name == "":
        print("Name cannot be empty.")
        return
    else:        
        if not weight_str.replace('.', '', 1).isdigit():
            print("Weight must be a positive number (e.g., 0.5, 2, 10).")
            return
        if not qty_str.isdigit():
            print("Quantity must be a positive whole number.")
            return

        weight = float(weight_str)
        qty = int(qty_str)

        if weight <= 0:
            print("Weight must be greater than 0.")
            return        
        if qty <= 0:
            print("Quantity must be greater than 0.")
            return
        else:
            # Compute new total weight
            items = get_all_items()
            current_total = calculate_total_weight(items)
            new_total = current_total + (weight * qty)

            if new_total > BAG_WEIGHT_CAPACITY:
                print(f"Cannot add items: adding {qty} x {name} ({weight} lbs each) "
                      f"would exceed the bag's capacity.")
                print(f"Current total: {current_total:.2f} lbs, "
                      f"Attempted total: {new_total:.2f} lbs, "
                      f"Capacity: {BAG_WEIGHT_CAPACITY} lbs.")
                return
            else:
                #INSERT into SQLite
                cursor.execute(
                    "INSERT INTO inventory (name, rarity, weight_per_item, quantity) VALUES (?, ?, ?, ?)",
                    (name, rarity if rarity != "" else None, weight, qty)
                )
                conn.commit()
                print(f"Added {qty} x {name} ({weight} lbs each).")

def search_items():
    term = input("\nEnter a name (or part of it) to search: ").strip()
    if term == "":
        print("Search term cannot be empty.")
        return
    cursor.execute(
        "SELECT id, name, rarity, weight_per_item, quantity FROM inventory WHERE name LIKE ? ORDER BY name",
        ('%' + term + '%',)
    )
    rows = cursor.fetchall()
    if rows:
        print("\n--- Search Results ---")
        for (item_id, name, rarity, weight, qty) in rows:
            rarity_label = rarity if rarity else "Common"
            print(f"[{item_id}] {name} (x{qty}) | {rarity_label} | {weight} lbs each")
    else:
        print("No items found matching that term.")

def show_totals():
    items = get_all_items()
    total_weight = calculate_total_weight(items)
    remaining = BAG_WEIGHT_CAPACITY - total_weight

    print("\n--- Bag Totals ---")
    print(f"Total Weight: {total_weight:.2f} lbs")
    print(f"Capacity: {BAG_WEIGHT_CAPACITY} lbs")
    if remaining < 0:
        print(f"Over capacity by {-remaining:.2f} lbs! (This should not happen if add checks are used.)")
    else:
        print(f"Remaining Capacity: {remaining:.2f} lbs")

# ---------------------------
# Main loop
# ---------------------------
def main():
    while True:
        show_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == '1':
            view_items()
        elif choice == '2':
            add_item()
        elif choice == '3':
            search_items()
        elif choice == '4':
            show_totals()
        elif choice == '5':
            print("The bag is hungry! Give it more!")
            break
        else:
            print("Invalid choice. Please select 1-5.")
if __name__ == "__main__":
    try:
        main()
    finally:        
        conn.close()

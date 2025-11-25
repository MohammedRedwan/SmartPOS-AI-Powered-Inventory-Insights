import sqlite3
DB_NAME="smartpos.db"
product_base_id=1000
import csv
import torch
import torch.nn as nn
sale_base_ID=2000

def get_conn():
  return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
 

    # Create products table if it doesn't exist
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            stock_qty INTEGER NOT NULL,
            reorder_level INTEGER NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    conn.commit()
    cur.close()
    conn.close()

def add_product():
    name = input("Enter product name: ").strip()

    conn = get_conn()
    cur = conn.cursor()

    # 1) Check if product with this name already exists
    cur.execute(
        "SELECT product_id, stock_qty, reorder_level FROM products WHERE name = ?",
        (name,)
    )
    row = cur.fetchone()

    if row is not None:
        # Product already exists
        product_id, stock_qty, reorder_level = row
        print(f"\n⚠️ Product '{name}' already exists with ID {product_id}.")
        print(f"   Current stock: {stock_qty}, Reorder level: {reorder_level}")

        choice = input("Do you want to add to this stock? (y/n): ").lower()

        if choice == "y":
            add_qty = int(input("Enter quantity to add: "))
            new_stock = stock_qty + add_qty

            cur.execute(
                "UPDATE products SET stock_qty = ? WHERE product_id = ?",
                (new_stock, product_id)
            )
            conn.commit()
            print(f"\n✅ Stock updated. New stock for '{name}': {new_stock}")
        else:
            print("\n❎ No changes made.")

        cur.close()
        conn.close()
        return  # IMPORTANT: stop here, don’t insert new product

    # 2) Product does NOT exist → create new one
    stock = int(input("Enter stock quantity: "))
    reorder = int(input("Enter reorder level: "))
    expiry = input("Enter expiry date (YYYY-MM-DD): ")

    cur.execute("SELECT COUNT(*) FROM products")
    (count,) = cur.fetchone()
    new_id = product_base_id + count + 1   # 1001, 1002, ...

    cur.execute(
    "INSERT INTO products (product_id, name, stock_qty, reorder_level, expiry_date) VALUES (?, ?, ?, ?, ?)",
    (new_id, name, stock, reorder, expiry)
)

    conn.commit()
    cur.close()
    conn.close()

    print(f"\n✅ New product added. ID = {new_id}")
    
def near_expiry_report():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT product_id, name, expiry_date
        FROM products
        WHERE expiry_date <= date('now', '+7 days')
    """)

    rows = cur.fetchall()

    print("\n-- Near Expiry Products (within 7 days) --")
    if not rows:
        print("✅ No near-expiry items.")
    else:
        for pid, name, exp in rows:
            print(f"ID: {pid} | Name: {name} | Expiry: {exp}")

    cur.close()
    conn.close()
        
def view_products():
  conn=get_conn()
  cur=conn.cursor()
  cur.execute("SELECT product_id, name,stock_qty,reorder_level FROM products")
  rows=cur.fetchall()
  print("--Product List --")
  if not rows:
    print("No Products Yet")
  else:  
   for pid,name,stock_qty,reorder_level in rows:
    print(f"ID: {pid} | Name: {name} | Stock: {stock_qty} | Reorder Level: {reorder_level}")   
  cur.close()
  conn.close()  
    
    
def record_sales():
  view_products()
  
  pid=int(input("Enter Product ID: ")) 
  qty=int(input("Enter Product Qty: "))
  conn=get_conn()
  cur=conn.cursor()
  cur.execute("SELECT product_id, name,stock_qty,reorder_level FROM products WHERE product_id= ?",(pid,))
  row=cur.fetchone()
  if row is None:
    print("❌ Product Not Found!!")
    cur.close()
    conn.close()
    return
  product_id,name,stock_qty,reorder_level=row
  if stock_qty < qty:
        print("🔴 Not Enough Products!!")
        cur.close()
        conn.close()
        return
  new_stock = stock_qty - qty
  cur.execute(
        "UPDATE products SET stock_qty = ? WHERE product_id = ?",
        (new_stock, product_id)
    )    
  # 2) Generate sale_id like 2001, 2002, ...
  cur.execute("SELECT COUNT(*) FROM sales")
  (count,) = cur.fetchone()
  sale_id = sale_base_ID + count + 1

    # 3) Insert into sales table
  cur.execute(
        "INSERT INTO sales (sale_id, product_id, quantity) VALUES (?, ?, ?)",
        (sale_id, product_id, qty)
    )
    
  conn.commit()
  cur.close()
  conn.close()
   
   
def sales_history():
    print("\n-- Sales List --")

    conn = get_conn()
    cur = conn.cursor()

    # Join sales with products to get product name
    cur.execute("""
        SELECT s.sale_id, p.name, s.quantity
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        ORDER BY s.sale_id
    """)

    rows = cur.fetchall()

    if not rows:
        print("No sales yet.")
    else:
        for sale_id, name, qty in rows:
            print(f"ID: {sale_id} | Name: {name} | Sold Items: {qty}")

    cur.close()
    conn.close()
    
def update_products():
  view_products()
  pid=int(input("\nEnter the ID: "))
  conn=get_conn()
  cur=conn.cursor()
  # Get existing product
  cur.execute(
        "SELECT product_id, name, stock_qty, reorder_level FROM products WHERE product_id = ?",
        (pid,)
    )
  rows=cur.fetchone()
  if rows is None:
    print("❌ Product Not Found!!")
    cur.close()
    conn.close()
    return
  product_id, name, stock_qty, reorder_level = rows
  print(f"\nCurrent Name         : {name}")
  print(f"Current Stock Qty    : {stock_qty}")
  print(f"Current Reorder Level: {reorder_level}")
  # Ask for new values (Enter = keep old)
  new_name = input("Enter new name (leave blank to keep same): ")
  new_stock = input("Enter new stock qty (leave blank to keep same): ")
  new_reorder = input("Enter new reorder level (leave blank to keep same): ")
  if new_name.strip() == "":
        new_name = name
  if new_stock.strip() == "":
      new_stock = stock_qty
  else:
      new_stock = int(new_stock)

  if new_reorder.strip() == "":
      new_reorder = reorder_level
  else:
      new_reorder = int(new_reorder)
  # Update in DB
  cur.execute(
        "UPDATE products SET name = ?, stock_qty = ?, reorder_level = ? WHERE product_id = ?",
        (new_name, new_stock, new_reorder, product_id)
    )    
  
def delete_product():
    view_products()
    pid = int(input("\nEnter Product ID to delete: "))

    conn = get_conn()
    cur = conn.cursor()

    # Check if product exists
    cur.execute(
        "SELECT product_id, name FROM products WHERE product_id = ?",
        (pid,)
    )
    row = cur.fetchone()

    if row is None:
        print("❌ Product Not Found!!")
        cur.close()
        conn.close()
        return

    product_id, name = row

    confirm = input(f"Are you sure you want to delete '{name}' (ID: {product_id})? (y/n): ").lower()
    if confirm != "y":
        print("❎ Delete cancelled.")
        cur.close()
        conn.close()
        return

    cur.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
    conn.commit()

    cur.close()
    conn.close()

    print("\n🗑️ Product deleted successfully!\n")  
    
  
       
def high_demand_reports():
  conn = get_conn()
  cur = conn.cursor()
  cur.execute("""
        SELECT p.product_id, p.name, SUM(s.quantity) AS total_sold
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_sold DESC
    """)

  rows = cur.fetchall()
  print("\n-- High Demand Products (Top Selling) --")
  if not rows:
        print("No sales yet.")
  else:
        for pid, name, total_sold in rows:
            print(f"ID: {pid} | Name: {name} | Total Sold: {total_sold}")

  cur.close()
  conn.close()
def export_high_demand_csv(filename="high_demand_report.csv"):
    conn = get_conn()
    cur = conn.cursor()

    # Same logic as high_demand_report()
    cur.execute("""
        SELECT p.product_id, p.name, SUM(s.quantity) AS total_sold
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_sold DESC
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    if not rows:
        print("\nNo sales yet. Nothing to export.")
        return

    # Write to CSV file
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        # header row
        writer.writerow(["product_id", "name", "total_sold"])
        # data rows
        writer.writerows(rows)

    print(f"\n✅ High demand report exported to {"high_demand.csv"}")
      
def low_selling_report(threshold=3):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.product_id,
               p.name,
               COALESCE(SUM(s.quantity), 0) AS total_sold
        FROM products p
        LEFT JOIN sales s ON p.product_id = s.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_sold ASC
    """)

    rows = cur.fetchall()

    print(f"\n-- Low Selling Products (total sold <= {threshold}) --")
    found = False
    for pid, name, total_sold in rows:
        if total_sold <= threshold:
            found = True
            print(f"ID: {pid} | Name: {name} | Total Sold: {total_sold}")

    if not found:
        print("No low-selling products based on this threshold.")

    cur.close()
    conn.close()    
def predict_demand_for_product():
    from math import ceil

    product_id = int(input("\nEnter Product ID to forecast demand for: "))

    conn = get_conn()
    cur = conn.cursor()

    # Get product name (for nicer output)
    cur.execute("SELECT name FROM products WHERE product_id = ?", (product_id,))
    row = cur.fetchone()
    if row is None:
        print("❌ Product not found.")
        cur.close()
        conn.close()
        return

    product_name = row[0]

    # Get historical sales for this product
    cur.execute(
        "SELECT sale_id, quantity FROM sales WHERE product_id = ? ORDER BY sale_id",
        (product_id,)
    )
    sales_rows = cur.fetchall()

    cur.close()
    conn.close()

    if len(sales_rows) < 3:
        print("⚠️ Not enough sales data to train a model (need at least 3 records).")
        return

    # x = 0,1,2,... (time steps), y = quantities
    quantities = [q for _, q in sales_rows]
    n = len(quantities)

    x = torch.arange(n, dtype=torch.float32).unsqueeze(1)   # shape [n,1]
    y = torch.tensor(quantities, dtype=torch.float32).unsqueeze(1)  # shape [n,1]

    # Tiny linear model: y = w*x + b
    model = nn.Linear(1, 1)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.1)
    loss_fn = nn.MSELoss()

    # Train for a few epochs
    for epoch in range(300):
        y_pred = model(x)
        loss = loss_fn(y_pred, y)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    # Predict demand for "next" time step
    next_x = torch.tensor([[n]], dtype=torch.float32)  # next index
    next_pred = model(next_x).item()
    next_pred = max(0, next_pred)   # avoid negative
    next_pred_rounded = ceil(next_pred)

    print(f"\n📈 Demand forecast for '{product_name}' (next period): ~{next_pred_rounded} units")
    print(f"(Raw model output: {next_pred:.2f}, trained on {n} past sales records)")    
     
def main():
    init_db()
    while True:
        print("-- SmartPOS --")
        a = int(input(
            "\n1. Add Product"
            "\n2. List Products"
            "\n3. Record Sale"
            "\n4. Sales History"
            "\n5. High Demand Report"
            "\n6. Low Selling Report"
            "\n7. Near Expiry Report"
            "\n8. Export High Demand CSV"
            "\n9. Forecast Demand (PyTorch)"
            "\n0. Exit"
            "\nChoose: "
            
        ))

        if a == 1:
            add_product()
        elif a == 2:
            view_products()
        elif a == 3:
            record_sales()
        elif a == 4:
            sales_history()
        elif a == 5:
            high_demand_reports()
        elif a == 6:
            low_selling_report()   # Uses default threshold=3
        elif a == 7:
            near_expiry_report()  
        elif a == 8:
            export_high_demand_csv()    
        elif a == 9:
             predict_demand_for_product()     
        elif a == 0:
            break
        else:
            print("Wrong Input")
       
if __name__ == "__main__":
    main()    
     
   


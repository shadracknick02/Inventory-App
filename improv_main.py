import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta
import json

class StockTakingApp:
    def __init__(self, filename="inventory.json"):
        self.filename = filename
        self.inventory_df = self.load_inventory()
        self.sales_history = self.load_sales_history()
        
    def load_inventory(self):
        """Load inventory from JSON file or create default if doesn't exist"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                return pd.DataFrame(data)
            except:
                print("Error loading inventory file. Creating new inventory.")
        
        # Create default inventory structure
        default_data = {
            'item': [],
            'item_color': [],
            'quantity': [],
            'price': [],
            'min_stock_level': []
        }
        return pd.DataFrame(default_data)
    
    def load_sales_history(self):
        """Load sales history from file"""
        sales_file = "sales_history.json"
        if os.path.exists(sales_file):
            try:
                with open(sales_file, 'r') as f:
                    return json.load(f)
            except:
                print("Error loading sales history. Creating new one.")
        return []
    
    def save_inventory(self):
        """Save inventory to JSON file"""
        with open(self.filename, 'w') as f:
            json.dump(self.inventory_df.to_dict('records'), f, indent=2)
    
    def save_sales_history(self):
        """Save sales history to file"""
        with open("sales_history.json", 'w') as f:
            json.dump(self.sales_history, f, indent=2)
    
    def find_item(self, item, color=None):
        """Find item with case-insensitive search and fuzzy matching"""
        item_lower = item.lower().strip()
        color_lower = color.lower().strip() if color else None
        
        # First try exact match (case insensitive)
        if color:
            mask = (self.inventory_df['item'].str.lower() == item_lower) & (self.inventory_df['item_color'].str.lower() == color_lower)
        else:
            mask = self.inventory_df['item'].str.lower() == item_lower
        
        exact_matches = self.inventory_df[mask]
        
        if not exact_matches.empty:
            return exact_matches
        
        # If no exact match, try partial matching
        if color:
            partial_mask = (self.inventory_df['item'].str.lower().str.contains(item_lower)) & (self.inventory_df['item_color'].str.lower().str.contains(color_lower))
        else:
            partial_mask = self.inventory_df['item'].str.lower().str.contains(item_lower)
        
        partial_matches = self.inventory_df[partial_mask]
        
        return partial_matches
    
    def add_item(self, item, color, quantity, price=0, min_stock_level=5):
        """Add a new item to inventory"""
        new_item = {
            'item': item.strip(),
            'item_color': color.strip(),
            'quantity': quantity,
            'price': price,
            'min_stock_level': min_stock_level
        }
        
        # Check if item already exists (case insensitive)
        existing = self.find_item(item, color)
        
        if not existing.empty:
            print(f"Item '{item}' in color '{color}' already exists!")
            print("Existing items:")
            for _, row in existing.iterrows():
                print(f"  - {row['item']} ({row['item_color']}) - Qty: {row['quantity']}")
            return False
        
        self.inventory_df = pd.concat([self.inventory_df, pd.DataFrame([new_item])], ignore_index=True)
        self.save_inventory()
        print(f"Added {quantity} units of {item} ({color}) to inventory.")
        return True
    
    def check_availability(self, item, color=None, quantity=1):
        """Check if an item is available in required quantity"""
        available_items = self.find_item(item, color)
        
        if available_items.empty:
            print(f"Item '{item}' not found in inventory.")
            # Show similar items
            similar_items = self.inventory_df[self.inventory_df['item'].str.lower().str.contains(item.lower())]
            if not similar_items.empty:
                print("Did you mean one of these?")
                for _, row in similar_items.iterrows():
                    print(f"  - {row['item']} ({row['item_color']})")
            return False
        
        found_available = False
        for _, row in available_items.iterrows():
            if row['quantity'] >= quantity:
                print(f"✓ Available: {row['quantity']} units of {row['item']} ({row['item_color']})")
                found_available = True
            else:
                print(f"✗ Insufficient stock: Only {row['quantity']} units available of {row['item']} ({row['item_color']})")
        
        return found_available
    
    def process_order(self, order_items):
        """Process an order and update inventory"""
        successful_orders = []
        failed_orders = []
        
        print("\nProcessing order...")
        
        for item in order_items:
            item_name = item['item']
            color = item.get('color')
            quantity = item['quantity']
            
            # Find the item (case insensitive)
            found_items = self.find_item(item_name, color)
            
            if found_items.empty:
                print(f"❌ Item '{item_name}' ({color}) not found in inventory.")
                failed_orders.append(item)
                continue
            
            # Use the first match (exact match preferred due to find_item logic)
            index = found_items.index[0]
            actual_item_name = self.inventory_df.at[index, 'item']
            actual_color = self.inventory_df.at[index, 'item_color']
            current_quantity = self.inventory_df.at[index, 'quantity']
            
            if current_quantity >= quantity:
                # Update inventory
                self.inventory_df.at[index, 'quantity'] = current_quantity - quantity
                
                # Record sale
                sale_record = {
                    'item': actual_item_name,
                    'item_color': actual_color,
                    'quantity': quantity,
                    'price': self.inventory_df.at[index, 'price'],
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                self.sales_history.append(sale_record)
                successful_orders.append({
                    'item': actual_item_name,
                    'color': actual_color,
                    'quantity': quantity
                })
                
                print(f"✅ Sold {quantity} units of {actual_item_name} ({actual_color})")
                
                # Check stock level and prompt for reorder if needed
                if self.inventory_df.at[index, 'quantity'] <= self.inventory_df.at[index, 'min_stock_level']:
                    self.prompt_reorder(actual_item_name, actual_color, self.inventory_df.at[index, 'quantity'])
            else:
                print(f"❌ Insufficient stock for {actual_item_name} ({actual_color}). Available: {current_quantity}")
                failed_orders.append(item)
        
        if successful_orders:
            self.save_inventory()
            self.save_sales_history()
            print(f"\n✅ Order partially processed! {len(successful_orders)} items successful, {len(failed_orders)} items failed.")
        else:
            print("\n❌ Order failed! No items were processed.")
        
        return successful_orders
    
    def prompt_reorder(self, item, color, current_quantity):
        """Prompt user to reorder when stock is low"""
        print(f"\n⚠️  LOW STOCK ALERT ⚠️")
        print(f"Item: {item} ({color})")
        print(f"Current quantity: {current_quantity}")
        print("Consider reordering this item soon!")
        
        response = input("Would you like to reorder now? (y/n): ").lower()
        if response == 'y':
            try:
                reorder_qty = int(input("Enter quantity to reorder: "))
                self.restock_item(item, color, reorder_qty)
            except ValueError:
                print("Invalid quantity entered.")
    
    def restock_item(self, item, color, quantity):
        """Restock an existing item"""
        found_items = self.find_item(item, color)
        
        if found_items.empty:
            print(f"Item '{item}' in color '{color}' not found. Use add_item to create new item.")
            
            # Show similar items
            similar = self.inventory_df[
                (self.inventory_df['item'].str.lower().str.contains(item.lower())) |
                (self.inventory_df['item_color'].str.lower().str.contains(color.lower()))
            ]
            if not similar.empty:
                print("Similar items found:")
                for _, row in similar.iterrows():
                    print(f"  - {row['item']} ({row['item_color']}) - Qty: {row['quantity']}")
            return False
        
        index = found_items.index[0]
        actual_item = self.inventory_df.at[index, 'item']
        actual_color = self.inventory_df.at[index, 'item_color']
        current_quantity = self.inventory_df.at[index, 'quantity']
        
        self.inventory_df.at[index, 'quantity'] = current_quantity + quantity
        
        self.save_inventory()
        print(f"✅ Restocked {quantity} units of {actual_item} ({actual_color}). New quantity: {self.inventory_df.at[index, 'quantity']}")
        return True
    
    def plot_monthly_sales(self):
        """Plot monthly sales for each item"""
        if not self.sales_history:
            print("No sales data available to plot.")
            return
        
        # Convert sales history to DataFrame
        sales_df = pd.DataFrame(self.sales_history)
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        sales_df['month'] = sales_df['date'].dt.to_period('M')
        sales_df['revenue'] = sales_df['quantity'] * sales_df['price']
        
        # Group by month and item
        monthly_sales = sales_df.groupby(['month', 'item'])['quantity'].sum().unstack(fill_value=0)
        monthly_revenue = sales_df.groupby(['month', 'item'])['revenue'].sum().unstack(fill_value=0)
        
        # Create subplots
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Plot quantity sold
        monthly_sales.plot(kind='bar', ax=ax1, title='Monthly Sales Quantity by Item')
        ax1.set_ylabel('Quantity Sold')
        ax1.legend(title='Items')
        ax1.tick_params(axis='x', rotation=45)
        
        # Plot revenue
        monthly_revenue.plot(kind='bar', ax=ax2, title='Monthly Sales Revenue by Item')
        ax2.set_ylabel('Revenue ($)')
        ax2.legend(title='Items')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        
        # Print summary statistics
        print("\nMonthly Sales Summary:")
        print(monthly_sales)
        print("\nMonthly Revenue Summary:")
        print(monthly_revenue)
    
    def display_inventory(self):
        """Display current inventory"""
        if self.inventory_df.empty:
            print("Inventory is empty.")
            return
        
        print("\nCurrent Inventory:")
        print("=" * 80)
        for _, row in self.inventory_df.iterrows():
            status = "⚠️ LOW STOCK" if row['quantity'] <= row['min_stock_level'] else "✓ OK"
            print(f"Item: {row['item']:15} | Color: {row['item_color']:10} | "
                  f"Qty: {row['quantity']:4.0f} | Price: ${row['price']:6.2f} | {status}")
        print("=" * 80)

def main():
    app = StockTakingApp()
    
    while True:
        print("\n📦 Stock Taking App")
        print("1. Display Inventory")
        print("2. Add New Item")
        print("3. Check Availability")
        print("4. Process Order")
        print("5. Restock Item")
        print("6. View Monthly Sales Chart")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ")
        
        if choice == '1':
            app.display_inventory()
            
        elif choice == '2':
            item = input("Enter item name: ")
            color = input("Enter item color: ")
            try:
                quantity = int(input("Enter quantity: "))
                price = float(input("Enter price: $"))
                min_stock = int(input("Enter minimum stock level: "))
                app.add_item(item, color, quantity, price, min_stock)
            except ValueError:
                print("Invalid input! Please enter valid numbers.")
                
        elif choice == '3':
            item = input("Enter item name: ")
            color = input("Enter item color (press enter to check all colors): ")
            color = color if color else None
            try:
                quantity = int(input("Enter quantity to check: "))
                app.check_availability(item, color, quantity)
            except ValueError:
                print("Invalid quantity!")
                
        elif choice == '4':
            order_items = []
            print("Enter order items (leave item name blank when done):")
            while True:
                item = input("Item name: ")
                if not item:
                    break
                color = input("Item color: ")
                try:
                    quantity = int(input("Quantity: "))
                    order_items.append({'item': item, 'color': color, 'quantity': quantity})
                except ValueError:
                    print("Invalid quantity!")
            
            if order_items:
                app.process_order(order_items)
                
        elif choice == '5':
            item = input("Enter item name: ")
            color = input("Enter item color: ")
            try:
                quantity = int(input("Enter restock quantity: "))
                app.restock_item(item, color, quantity)
            except ValueError:
                print("Invalid quantity!")
                
        elif choice == '6':
            app.plot_monthly_sales()
            
        elif choice == '7':
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns

class StockTakingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📦 Stock Taking Inventory System")
        self.root.geometry("1200x800")
        
        # Initialize the backend
        self.app = StockTakingApp()
        
        # Set style
        self.setup_styles()
        
        # Create GUI
        self.create_gui()
        
        # Load initial data
        self.refresh_inventory()
    
    def setup_styles(self):
        self.style = ttk.Style()
        self.style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Header.TLabel', font=('Arial', 12, 'bold'))
        self.style.configure('Success.TButton', background='#28a745')
        self.style.configure('Warning.TLabel', foreground='#dc3545')
    
    def create_gui(self):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.inventory_tab = ttk.Frame(self.notebook)
        self.sales_tab = ttk.Frame(self.notebook)
        self.analytics_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.dashboard_tab, text='📊 Dashboard')
        self.notebook.add(self.inventory_tab, text='📦 Inventory')
        self.notebook.add(self.sales_tab, text='💰 Sales')
        self.notebook.add(self.analytics_tab, text='📈 Analytics')
        
        self.setup_dashboard_tab()
        self.setup_inventory_tab()
        self.setup_sales_tab()
        self.setup_analytics_tab()
    
    def setup_dashboard_tab(self):
        # Dashboard header
        header = ttk.Label(self.dashboard_tab, text="Inventory Dashboard", style='Title.TLabel')
        header.pack(pady=10)
        
        # Stats frame
        stats_frame = ttk.LabelFrame(self.dashboard_tab, text="Quick Stats")
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        stats_content = ttk.Frame(stats_frame)
        stats_content.pack(fill='x', padx=10, pady=10)
        
        self.total_items_label = ttk.Label(stats_content, text="Total Items: 0")
        self.total_items_label.grid(row=0, column=0, padx=20, pady=5, sticky='w')
        
        self.low_stock_label = ttk.Label(stats_content, text="Low Stock Items: 0", style='Warning.TLabel')
        self.low_stock_label.grid(row=0, column=1, padx=20, pady=5, sticky='w')
        
        self.total_value_label = ttk.Label(stats_content, text="Total Inventory Value: $0.00")
        self.total_value_label.grid(row=1, column=0, padx=20, pady=5, sticky='w')
        
        # Quick actions frame
        actions_frame = ttk.LabelFrame(self.dashboard_tab, text="Quick Actions")
        actions_frame.pack(fill='x', padx=10, pady=5)
        
        actions_content = ttk.Frame(actions_frame)
        actions_content.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(actions_content, text="Add New Item", 
                  command=self.show_add_item_dialog).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(actions_content, text="Process Order", 
                  command=self.show_order_dialog).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(actions_content, text="Check Stock", 
                  command=self.show_stock_check_dialog).grid(row=0, column=2, padx=5, pady=5)
        
        # Low stock alerts frame
        self.alerts_frame = ttk.LabelFrame(self.dashboard_tab, text="🔔 Low Stock Alerts")
        self.alerts_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.alerts_text = scrolledtext.ScrolledText(self.alerts_frame, height=8)
        self.alerts_text.pack(fill='both', expand=True, padx=10, pady=10)
        self.alerts_text.config(state=tk.DISABLED)
    
    def setup_inventory_tab(self):
        # Inventory management frame
        management_frame = ttk.Frame(self.inventory_tab)
        management_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(management_frame, text="Add New Item", 
                  command=self.show_add_item_dialog).pack(side='left', padx=5)
        ttk.Button(management_frame, text="Restock Item", 
                  command=self.show_restock_dialog).pack(side='left', padx=5)
        ttk.Button(management_frame, text="Refresh", 
                  command=self.refresh_inventory).pack(side='left', padx=5)
        
        # Inventory table
        table_frame = ttk.LabelFrame(self.inventory_tab, text="Current Inventory")
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create treeview
        columns = ('Item', 'Color', 'Quantity', 'Price', 'Min Stock', 'Status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.tree.pack(side='left', fill='both', expand=True)
    
    def setup_sales_tab(self):
        # Sales input frame
        input_frame = ttk.LabelFrame(self.sales_tab, text="Process Order")
        input_frame.pack(fill='x', padx=10, pady=5)
        
        # Order items frame
        order_frame = ttk.Frame(input_frame)
        order_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(order_frame, text="Item:").grid(row=0, column=0, padx=5, pady=5)
        self.order_item_var = tk.StringVar()
        ttk.Entry(order_frame, textvariable=self.order_item_var, width=20).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(order_frame, text="Color:").grid(row=0, column=2, padx=5, pady=5)
        self.order_color_var = tk.StringVar()
        ttk.Entry(order_frame, textvariable=self.order_color_var, width=15).grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(order_frame, text="Quantity:").grid(row=0, column=4, padx=5, pady=5)
        self.order_qty_var = tk.StringVar()
        ttk.Entry(order_frame, textvariable=self.order_qty_var, width=10).grid(row=0, column=5, padx=5, pady=5)
        
        ttk.Button(order_frame, text="Add to Order", 
                  command=self.add_to_order).grid(row=0, column=6, padx=5, pady=5)
        
        # Current order frame
        self.current_order_frame = ttk.LabelFrame(self.sales_tab, text="Current Order Items")
        self.current_order_frame.pack(fill='x', padx=10, pady=5)
        
        self.order_text = scrolledtext.ScrolledText(self.current_order_frame, height=6)
        self.order_text.pack(fill='both', expand=True, padx=10, pady=10)
        self.order_text.config(state=tk.DISABLED)
        
        # Order buttons
        button_frame = ttk.Frame(self.sales_tab)
        button_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(button_frame, text="Process Order", 
                  command=self.process_current_order, style='Success.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Clear Order", 
                  command=self.clear_order).pack(side='left', padx=5)
        
        # Initialize order list
        self.current_order = []
    
    def setup_analytics_tab(self):
        # Analytics controls
        controls_frame = ttk.Frame(self.analytics_tab)
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(controls_frame, text="Generate Sales Report", 
                  command=self.generate_sales_report).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="Refresh Charts", 
                  command=self.refresh_charts).pack(side='left', padx=5)
        
        # Charts frame
        self.charts_frame = ttk.Frame(self.analytics_tab)
        self.charts_frame.pack(fill='both', expand=True, padx=10, pady=5)
    
    # Dialog windows
    def show_add_item_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Item")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Item Name:").pack(pady=5)
        item_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=item_var, width=30).pack(pady=5)
        
        ttk.Label(dialog, text="Color:").pack(pady=5)
        color_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=color_var, width=30).pack(pady=5)
        
        ttk.Label(dialog, text="Quantity:").pack(pady=5)
        qty_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=qty_var, width=30).pack(pady=5)
        
        ttk.Label(dialog, text="Price:").pack(pady=5)
        price_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=price_var, width=30).pack(pady=5)
        
        ttk.Label(dialog, text="Min Stock Level:").pack(pady=5)
        min_stock_var = tk.StringVar(value="5")
        ttk.Entry(dialog, textvariable=min_stock_var, width=30).pack(pady=5)
        
        def add_item():
            try:
                self.app.add_item(
                    item_var.get(),
                    color_var.get(),
                    int(qty_var.get()),
                    float(price_var.get()),
                    int(min_stock_var.get())
                )
                self.refresh_inventory()
                dialog.destroy()
                messagebox.showinfo("Success", "Item added successfully!")
            except ValueError as e:
                messagebox.showerror("Error", "Please check your input values!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add item: {str(e)}")
        
        ttk.Button(dialog, text="Add Item", command=add_item).pack(pady=10)
    
    def show_restock_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Restock Item")
        dialog.geometry("300x200")
        
        ttk.Label(dialog, text="Item Name:").pack(pady=5)
        item_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=item_var, width=25).pack(pady=5)
        
        ttk.Label(dialog, text="Color:").pack(pady=5)
        color_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=color_var, width=25).pack(pady=5)
        
        ttk.Label(dialog, text="Quantity to Add:").pack(pady=5)
        qty_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=qty_var, width=25).pack(pady=5)
        
        def restock():
            try:
                if self.app.restock_item(item_var.get(), color_var.get(), int(qty_var.get())):
                    self.refresh_inventory()
                    dialog.destroy()
                    messagebox.showinfo("Success", "Item restocked successfully!")
                else:
                    messagebox.showerror("Error", "Item not found!")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid quantity!")
        
        ttk.Button(dialog, text="Restock", command=restock).pack(pady=10)
    
    def show_stock_check_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Check Stock Availability")
        dialog.geometry("300x200")
        
        ttk.Label(dialog, text="Item Name:").pack(pady=5)
        item_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=item_var, width=25).pack(pady=5)
        
        ttk.Label(dialog, text="Color (optional):").pack(pady=5)
        color_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=color_var, width=25).pack(pady=5)
        
        ttk.Label(dialog, text="Quantity Needed:").pack(pady=5)
        qty_var = tk.StringVar(value="1")
        ttk.Entry(dialog, textvariable=qty_var, width=25).pack(pady=5)
        
        result_text = scrolledtext.ScrolledText(dialog, height=6, width=40)
        result_text.pack(pady=10)
        result_text.config(state=tk.DISABLED)
        
        def check_stock():
            result_text.config(state=tk.NORMAL)
            result_text.delete(1.0, tk.END)
            
            color = color_var.get() if color_var.get() else None
            try:
                quantity = int(qty_var.get())
                self.app.check_availability(item_var.get(), color, quantity)
                
                # Show similar items
                found_items = self.app.find_item(item_var.get(), color)
                if not found_items.empty:
                    result_text.insert(tk.END, "\n\nMatching Items:\n")
                    for _, row in found_items.iterrows():
                        status = "LOW STOCK" if row['quantity'] <= row['min_stock_level'] else "OK"
                        result_text.insert(tk.END, 
                                         f"- {row['item']} ({row['item_color']}): {row['quantity']} units - {status}\n")
                
            except ValueError:
                result_text.insert(tk.END, "Please enter a valid quantity!")
            
            result_text.config(state=tk.DISABLED)
        
        ttk.Button(dialog, text="Check Availability", command=check_stock).pack(pady=5)
    
    def show_order_dialog(self):
        self.notebook.select(self.sales_tab)
    
    # Order management methods
    def add_to_order(self):
        item = self.order_item_var.get()
        color = self.order_color_var.get()
        try:
            quantity = int(self.order_qty_var.get())
            
            if not item:
                messagebox.showwarning("Warning", "Please enter an item name!")
                return
            
            self.current_order.append({
                'item': item,
                'color': color,
                'quantity': quantity
            })
            
            self.update_order_display()
            
            # Clear input fields
            self.order_item_var.set("")
            self.order_color_var.set("")
            self.order_qty_var.set("")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
    
    def update_order_display(self):
        self.order_text.config(state=tk.NORMAL)
        self.order_text.delete(1.0, tk.END)
        
        if not self.current_order:
            self.order_text.insert(tk.END, "No items in current order.")
        else:
            total_items = 0
            for i, item in enumerate(self.current_order, 1):
                self.order_text.insert(tk.END, 
                                     f"{i}. {item['item']} ({item['color']}) - Qty: {item['quantity']}\n")
                total_items += item['quantity']
            
            self.order_text.insert(tk.END, f"\nTotal Items: {total_items}")
        
        self.order_text.config(state=tk.DISABLED)
    
    def clear_order(self):
        self.current_order = []
        self.update_order_display()
    
    def process_current_order(self):
        if not self.current_order:
            messagebox.showwarning("Warning", "No items in current order!")
            return
        
        successful = self.app.process_order(self.current_order)
        if successful:
            self.clear_order()
            self.refresh_inventory()
            messagebox.showinfo("Success", f"Order processed! {len(successful)} items sold.")
        else:
            messagebox.showerror("Error", "Order failed! Check stock availability.")
    
    # Data refresh methods
    def refresh_inventory(self):
        # Update treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        low_stock_count = 0
        total_value = 0
        
        for _, row in self.app.inventory_df.iterrows():
            status = "LOW STOCK" if row['quantity'] <= row['min_stock_level'] else "OK"
            if status == "LOW STOCK":
                low_stock_count += 1
            
            total_value += row['quantity'] * row['price']
            
            self.tree.insert("", "end", values=(
                row['item'], row['item_color'], row['quantity'], 
                f"${row['price']:.2f}", row['min_stock_level'], status
            ))
        
        # Update stats
        self.total_items_label.config(text=f"Total Items: {len(self.app.inventory_df)}")
        self.low_stock_label.config(text=f"Low Stock Items: {low_stock_count}")
        self.total_value_label.config(text=f"Total Inventory Value: ${total_value:.2f}")
        
        # Update alerts
        self.update_alerts()
    
    def update_alerts(self):
        self.alerts_text.config(state=tk.NORMAL)
        self.alerts_text.delete(1.0, tk.END)
        
        low_stock_items = self.app.inventory_df[
            self.app.inventory_df['quantity'] <= self.app.inventory_df['min_stock_level']
        ]
        
        if low_stock_items.empty:
            self.alerts_text.insert(tk.END, "No low stock alerts! All items are sufficiently stocked.")
        else:
            self.alerts_text.insert(tk.END, "⚠️ LOW STOCK ALERTS ⚠️\n\n")
            for _, row in low_stock_items.iterrows():
                self.alerts_text.insert(tk.END, 
                                      f"• {row['item']} ({row['item_color']}): {row['quantity']} units left\n")
        
        self.alerts_text.config(state=tk.DISABLED)
    
    def generate_sales_report(self):
        if not self.app.sales_history:
            messagebox.showinfo("Info", "No sales data available for report.")
            return
        
        # Create sales report dialog
        report_dialog = tk.Toplevel(self.root)
        report_dialog.title("Sales Report")
        report_dialog.geometry("600x400")
        
        report_text = scrolledtext.ScrolledText(report_dialog, width=70, height=20)
        report_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Generate report
        sales_df = pd.DataFrame(self.app.sales_history)
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        sales_df['revenue'] = sales_df['quantity'] * sales_df['price']
        
        total_revenue = sales_df['revenue'].sum()
        total_items_sold = sales_df['quantity'].sum()
        
        report_text.insert(tk.END, "📊 SALES REPORT\n")
        report_text.insert(tk.END, "="*50 + "\n")
        report_text.insert(tk.END, f"Total Revenue: ${total_revenue:.2f}\n")
        report_text.insert(tk.END, f"Total Items Sold: {total_items_sold}\n")
        report_text.insert(tk.END, f"Total Transactions: {len(sales_df)}\n")
        report_text.insert(tk.END, "="*50 + "\n\n")
        
        # Top selling items
        top_items = sales_df.groupby('item')['quantity'].sum().sort_values(ascending=False)
        report_text.insert(tk.END, "Top Selling Items:\n")
        for item, qty in top_items.head(5).items():
            report_text.insert(tk.END, f"  - {item}: {qty} units\n")
        
        report_text.config(state=tk.DISABLED)
    
    def refresh_charts(self):
        # Clear existing charts
        for widget in self.charts_frame.winfo_children():
            widget.destroy()
        
        if not self.app.sales_history:
            ttk.Label(self.charts_frame, text="No sales data available for charts.").pack(pady=20)
            return
        
        # Generate charts
        self.app.plot_monthly_sales()

# Keep your original StockTakingApp class here (unchanged)
class StockTakingApp:
    # ... (Your original StockTakingApp class code goes here exactly as before)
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
        
        # In GUI version, this will be handled by the GUI alerts
        pass
    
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

def main():
    root = tk.Tk()
    app = StockTakingGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
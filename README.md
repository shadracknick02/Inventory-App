# 📦 Stock Taking App

A comprehensive inventory management system built with Python that helps you track stock levels, process orders, manage inventory, and analyze sales performance.

## ✨ Features

### 📊 Inventory Management
- **Add & Track Items**: Store items with details like name, color, quantity, price, and minimum stock levels
- **Real-time Updates**: Automatic inventory updates when processing orders
- **Low Stock Alerts**: Get notified when items reach minimum stock levels
- **Persistent Storage**: All data saved to JSON files for data persistence

### 🔍 Smart Search & Availability
- **Case-Insensitive Search**: Find items regardless of capitalization
- **Fuzzy Matching**: Smart suggestions for similar items
- **Multi-color Support**: Track different color variants of the same item
- **Stock Availability**: Check if items are available in required quantities

### 💰 Order Processing
- **Batch Order Processing**: Handle multiple items in a single order
- **Automatic Inventory Updates**: Quantities automatically adjust after sales
- **Sales History**: Complete record of all transactions with timestamps
- **Order Validation**: Prevents overselling with stock verification

### 📈 Analytics & Reporting
- **Monthly Sales Charts**: Visualize sales quantity and revenue trends
- **Revenue Tracking**: Monitor financial performance by item
- **Sales Summary**: Detailed statistics and insights
- **Interactive Plots**: Matplotlib-based visualizations

### 🔄 Stock Management
- **Restock Functionality**: Easy replenishment of inventory
- **Reorder Prompts**: Automatic suggestions when stock is low
- **Minimum Stock Levels**: Customizable thresholds for each item

## 🚀 Installation

### Prerequisites
- Python 3.6 or higher
- Required Python packages:

### Dependencies
```bash
pip install pandas matplotlib
```

### Quick Start
1. Clone or download the script
2. Run the application:
```bash
python stock_taking_app.py
```

## 📋 Usage Guide

### 1. Display Inventory
View all items with current stock levels, prices, and low stock warnings.

### 2. Add New Item
Add new products to your inventory:
- Item name and color
- Initial quantity
- Selling price
- Minimum stock level for alerts

### 3. Check Availability
Verify if items are in stock before processing orders.

### 4. Process Order
Sell multiple items in one transaction:
- Automatic inventory deduction
- Sales history recording
- Low stock alerts triggered automatically

### 5. Restock Item
Replenish inventory for existing items.

### 6. View Monthly Sales Chart
Generate visual reports showing:
- Monthly sales quantities by item
- Revenue trends over time
- Comparative performance analysis

### 7. Exit
Safely close the application with all data saved.

## 🗂️ Data Structure

### Inventory Format
```json
{
  "item": "Doll",
  "item_color": "red",
  "quantity": 5,
  "price": 40.0,
  "min_stock_level": 2
}
```

### Sales History
```json
{
  "item": "Doll",
  "item_color": "red",
  "quantity": 2,
  "price": 40.0,
  "date": "2024-01-15 14:30:00"
}
```

## 🔧 Technical Details

### File Management
- **inventory.json**: Main inventory database
- **sales_history.json**: Complete sales records
- **Automatic backups**: Data persists between sessions

### Search Features
- Case-insensitive item matching
- Partial name matching
- Color variant support
- Smart suggestions for misspelled items

### Error Handling
- Input validation for numbers and prices
- Graceful handling of missing files
- Clear error messages with suggestions

## 📊 Sample Workflow

1. **Setup**: Add initial inventory items
2. **Daily Operations**: Process customer orders
3. **Monitoring**: Check inventory levels regularly
4. **Restocking**: Replenish low stock items
5. **Analysis**: Review monthly sales performance

## 🎯 Business Benefits

- **Reduce Stockouts**: Automatic low stock alerts prevent missed sales
- **Optimize Inventory**: Data-driven decisions on popular items
- **Save Time**: Automated tracking and reporting
- **Improve Accuracy**: Eliminate manual counting errors
- **Financial Insights**: Track revenue and sales patterns

## 🛠️ Customization

The app can be easily extended with:
- Additional item attributes (size, category, supplier)
- Advanced reporting features
- Email notifications for low stock
- Barcode integration
- Multi-user support

## ❓ Troubleshooting

### Common Issues
- **"Item not found"**: Check spelling or use partial names
- **No sales data**: Process some orders first to generate charts
- **File errors**: Ensure write permissions in the directory

### Data Recovery
- Backups are automatically created
- JSON files can be manually edited if needed
- Sales history is preserved separately

## 📞 Support

For issues or feature requests, please check:
1. Ensure all dependencies are installed
2. Verify file permissions in the working directory
3. Check that input data is in correct format

---

**Start managing your inventory efficiently today!** 🚀

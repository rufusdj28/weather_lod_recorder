# Weather Log Recorder - Setup Instructions

## Overview
Weather Log Recorder is a complete Python application that fetches weather data from OpenWeatherMap API, stores it in a MySQL database, and provides a user-friendly Tkinter GUI for managing and visualizing weather records.

---

## Prerequisites

1. **Python** (version 3.7 or higher)
   - Download from: https://www.python.org/downloads/
   - During installation, check "Add Python to PATH"

2. **MySQL Server** (version 5.7 or higher)
   - Download from: https://dev.mysql.com/downloads/mysql/
   - Install and start MySQL Server
   - Note your root password

3. **OpenWeatherMap API Key** (FREE)
   - Sign up at: https://openweathermap.org/api
   - Create a free account
   - Get your API key from the API keys section

---

## Installation Steps

### 1. Install Python Dependencies

Open Command Prompt/Terminal and navigate to the project folder:

```bash
cd d:\Python MP
```

Install required packages:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install requests
pip install mysql-connector-python
pip install matplotlib
```

### 2. Setup MySQL Database

1. Open MySQL Command Line Client or MySQL Workbench
2. Connect as root with your password
3. The application will automatically create the `weather_db` database and `weather_logs` table on first run

---

## Configuration

### 1. Add MySQL Password (if required)

Open `weather_log_recorder.py` and find this section (around line 33):

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Change this to your MySQL password
    'database': 'weather_db'
}
```

Replace the empty password with your MySQL root password:

```python
'password': 'your_mysql_password_here',
```

### 2. Add OpenWeatherMap API Key

Find this section (around line 42):

```python
API_KEY = 'YOUR_API_KEY_HERE'  # Get free API key from openweathermap.org
```

Replace with your API key:

```python
API_KEY = 'your_actual_api_key_here'
```

Example:
```python
API_KEY = 'f8d4f6e9c7b2a1d3e5f9g8h2i3j4k5l6'
```

---

## Running the Application

### Method 1: Command Line

```bash
python weather_log_recorder.py
```

### Method 2: Double-click

Simply double-click `weather_log_recorder.py` to run it.

### Method 3: IDE

Open the file in VS Code, PyCharm, or any Python IDE and run it.

---

## Features Guide

### 1. **Fetch Live Weather**
   - Enter a city name in the input field
   - Click "Fetch Live Weather" button or press Enter
   - The application fetches real-time weather data from OpenWeatherMap
   - Temperature, humidity, and weather condition are displayed

### 2. **Save Record**
   - After fetching weather data, click "Save Record"
   - The data is saved to MySQL with the current date
   - A confirmation message appears on success

### 3. **View Records**
   - Click "View Records" to open the records window
   - See all stored weather records in a table
   - **Search functionality:**
     - Select "City" to search by city name
     - Select "Date" to search by specific date (format: YYYY-MM-DD)
     - Select "All Records" to view everything
   - **Delete:** Select a record and click "Delete Selected"
   - **Refresh:** Click "Refresh" to reload all records

### 4. **Plot Graph** (Bonus Feature)
   - Click "Plot Graph" to visualize temperature trends
   - Shows temperature vs. date for all stored records
   - Helps identify weather patterns over time

### 5. **Dark Theme UI**
   - Modern, comfortable dark interface
   - Color-coded buttons for different actions
   - Responsive design that adapts to window resizing

---

## Database Structure

The MySQL database is automatically created with the following structure:

```sql
Database: weather_db

Table: weather_logs
  - id (INT, Primary Key, Auto Increment)
  - date (DATE)
  - city (VARCHAR)
  - temperature (FLOAT)
  - humidity (FLOAT)
  - condition (VARCHAR)
```

---

## Troubleshooting

### 1. "API_KEY Error"
   - **Problem:** API key not configured
   - **Solution:** Add your OpenWeatherMap API key to the script
   - **Sign up at:** https://openweathermap.org/api

### 2. "City not found"
   - **Problem:** You entered an invalid city name
   - **Solution:** Use correct city names (e.g., "New York" instead of "ny")

### 3. "Connection Error / No module named requests"
   - **Problem:** Dependencies not installed
   - **Solution:** Run `pip install -r requirements.txt`

### 4. "MySQL Connection Error"
   - **Problem:** MySQL not running or credentials incorrect
   - **Solution:**
     1. Start MySQL Server
     2. Check your password in DB_CONFIG
     3. Ensure MySQL is accessible on localhost

### 5. "Database 'weather_db' doesn't exist"
   - **Problem:** Application couldn't create the database
   - **Solution:**
     1. Check MySQL is running
     2. Verify credentials are correct
     3. Run the application again

### 6. "Internet Connection Error"
   - **Problem:** Can't fetch weather data
   - **Solution:**
     1. Check your internet connection
     2. Verify OpenWeatherMap API is accessible
     3. Check API key is valid

---

## Code Structure

```
weather_log_recorder.py
├── Configuration (API & Database settings)
├── Database Functions
│   ├── create_database()
│   ├── create_table()
│   ├── save_weather_to_db()
│   ├── get_all_records()
│   ├── search_records()
│   └── delete_record()
├── API Functions
│   └── fetch_weather()
├── GUI Class (WeatherLogRecorder)
│   ├── __init__()
│   ├── setup_styles()
│   ├── create_widgets()
│   ├── fetch_and_display_weather()
│   ├── save_weather_record()
│   ├── show_records_window()
│   ├── load_records()
│   └── show_graph_window()
└── Main Execution
```

---

## Features Implemented

✅ Modern dark-themed Tkinter GUI  
✅ City weather input with validation  
✅ OpenWeatherMap API integration  
✅ Real-time weather fetching (temperature, humidity, condition)  
✅ MySQL database storage  
✅ View all records in table format  
✅ Search by city or date  
✅ Delete records  
✅ Temperature vs. date graph visualization  
✅ Automatic date recording  
✅ Error handling for network and database issues  
✅ Threading to prevent GUI freezing  
✅ Clean, modular, well-commented code  

---

## Example Usage

1. **Start the application**
   ```bash
   python weather_log_recorder.py
   ```

2. **Fetch weather for a city**
   - Type "London" in the city field
   - Click "Fetch Live Weather"
   - See temperature, humidity displayed

3. **Save the record**
   - Click "Save Record"
   - Data is saved to MySQL

4. **View saved records**
   - Click "View Records"
   - See table of all saved weather data

5. **Search records**
   - In the records window, select "City"
   - Type a city name and click "Search"
   - View filtered results

6. **Plot trends**
   - Click "Plot Graph"
   - See temperature changes over time

---

## Customization

### Change Dark Theme Colors

Edit the color definitions in the `__init__` method:

```python
self.bg_color = "#1e1e1e"          # Background
self.fg_color = "#ffffff"          # Foreground text
self.accent_color = "#0d47a1"      # Accent
self.button_color = "#1976d2"      # Button color
self.button_hover = "#1565c0"      # Hover color
```

### Use Different API Units

Change `'units': 'metric'` in the `fetch_weather()` function:
- `'metric'` - Celsius (default)
- `'imperial'` - Fahrenheit

---

## Security Notes

1. **Never commit API keys** to version control
2. **Use environment variables** for sensitive data in production
3. **Secure your MySQL password** - never share it
4. **Use MySQL user account** with limited privileges for production

---

## Support & Resources

- **OpenWeatherMap API Docs:** https://openweathermap.org/api
- **Python Tkinter Docs:** https://docs.python.org/3/library/tkinter.html
- **MySQL Connector Docs:** https://dev.mysql.com/doc/connector-python/en/
- **Matplotlib Docs:** https://matplotlib.org/

---

## Version History

**v1.0** (Current)
- Initial release
- All core features implemented
- Dark theme UI
- Graph visualization
- Full CRUD operations

---

## License

This project is open-source and available for personal and educational use.

---

## Author Notes

This application demonstrates:
- Object-oriented Python programming
- Tkinter GUI development with ttk
- MySQL integration and CRUD operations
- REST API consumption
- Threading for responsive UI
- Data visualization with matplotlib
- Error handling and validation
- Code modularity and best practices

Happy weather tracking!

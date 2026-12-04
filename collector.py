import sqlite3
import requests
import time
import joblib
import pandas as pd
from apscheduler.schedulers.blocking import BlockingScheduler

# --- 1. LOAD THE TRAINED AI MODEL ---
try:
    model = joblib.load('model/severity_model.pkl')
    print("Collector: AI severity model loaded successfully.")
except FileNotFoundError:
    print("Collector: ERROR - 'severity_model.pkl' not found. Please run train_model.py first.")
    model = None
    exit()

# --- 2. CONFIGURATION & REAL-WORLD THRESHOLDS ---

# Real World Thresholds (Change these to 0.1 and 0.0 only for Demo)
# EARTHQUAKE_ALERT_MAGNITUDE = 5.0
# RAIN_THRESHOLD_MM_PER_HOUR = 20


EARTHQUAKE_ALERT_MAGNITUDE = 0.1  
RAIN_THRESHOLD_MM_PER_HOUR = 0.0 


USGS_EARTHQUAKE_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"

# Target cities list
CITIES_DB = {
    'Telangana': [
        {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867},
        {"name": "Warangal", "lat": 17.9689, "lon": 79.5941},
        {"name": "Nizamabad", "lat": 18.6725, "lon": 78.0941},
        {"name": "Karimnagar", "lat": 18.4386, "lon": 79.1288}
    ],
    'India': [
        {"name": "New Delhi", "lat": 28.6139, "lon": 77.2090},
        {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
        {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
        {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639},
        {"name": "Bangalore", "lat": 12.9716, "lon": 77.5946},
        {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867}
    ],
    'Global': [
        {"name": "New York", "lat": 40.7128, "lon": -74.0060},
        {"name": "London", "lat": 51.5074, "lon": -0.1278},
        {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503},
        {"name": "Sydney", "lat": -33.8688, "lon": 151.2093},
        {"name": "New Delhi", "lat": 28.6139, "lon": 77.2090}
    ]
}

# --- 3. DATABASE FUNCTIONS ---
def get_db_connection():
    conn = sqlite3.connect('database/database.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_system_settings():
    """Fetches settings dynamically from the database."""
    conn = get_db_connection()
    settings_rows = conn.execute("SELECT setting_name, setting_value FROM system_settings").fetchall()
    conn.close()
    return {row['setting_name']: row['setting_value'] for row in settings_rows}

# --- 4. GEOGRAPHICAL HELPER FUNCTIONS ---
def get_region_bbox(region_name):
    if region_name == 'India':
        return {'north': 37.1, 'south': 6.7, 'east': 97.4, 'west': 68.1}
    if region_name == 'Telangana':
        return {'north': 19.9, 'south': 15.8, 'east': 81.3, 'west': 77.2}
    return None # Global

def is_in_bbox(lon, lat, bbox):
    if not bbox: return True
    return bbox['south'] <= lat <= bbox['north'] and bbox['west'] <= lon <= bbox['east']

def is_alert_already_sent(event_id):
    conn = get_db_connection()
    alert = conn.execute("SELECT id FROM alerts WHERE event_id = ?", (event_id,)).fetchone()
    conn.close()
    return alert is not None

def save_alert_to_db(event_id, source, location, severity, message):
    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO alerts (event_id, source, location, severity, message, status) VALUES (?, ?, ?, ?, ?, ?)",
            (event_id, source, location, severity, message, 'Pending')
        )
        conn.commit()
        conn.close()
        print(f"SUCCESS: Saved pending '{severity}' alert for event {event_id}.")
    except sqlite3.IntegrityError:
        print(f"INFO: Alert for event_id {event_id} already exists. Skipping.")

# --- 5. CHECK EARTHQUAKES (REAL LOGIC) ---
def check_earthquakes():
    # 1. Fetch settings from DB (Dynamic)
    settings = get_system_settings()
    current_region = settings.get('ALERT_REGION', 'Global') # Default to Global if not set

    print(f"Collector: Checking for earthquakes in region: {current_region}...")
    region_bbox = get_region_bbox(current_region)

    try:
        response = requests.get(USGS_EARTHQUAKE_URL)
        data = response.json()
        
        for feature in data['features']:
            event_id = feature['id']
            coords = feature['geometry']['coordinates']
            lon, lat, depth = coords[0], coords[1], coords[2]

            # Check Location Filter
            if is_in_bbox(lon, lat, region_bbox):
                if not is_alert_already_sent(event_id):
                    magnitude = feature['properties']['mag']
                    
                    if magnitude > EARTHQUAKE_ALERT_MAGNITUDE:
                        # AI Prediction
                        prediction_df = pd.DataFrame([[magnitude, depth]], columns=['magnitude', 'depth'])
                        predicted_severity = model.predict(prediction_df)[0]
                        location = feature['properties']['place']
                        
                        print(f"ALERT TRIGGERED (Earthquake): AI predicts '{predicted_severity}' event at {location}")
                        
                        message = f"AI-Predicted {predicted_severity} Earthquake Alert: A magnitude {magnitude} earthquake at {depth:.2f}km depth has occurred near {location}."
                        save_alert_to_db(event_id, 'USGS/AI Model', location, predicted_severity, message)
    except Exception as e:
        print(f"ERROR fetching earthquake data: {e}")

# --- 6. CHECK FLOODS (REAL LOGIC) ---
def check_floods():
    # 1. Fetch settings from DB (Dynamic)
    settings = get_system_settings()
    api_key = settings.get('OWM_API_KEY') # <--- KEY FETCHED HERE
    current_region = settings.get('ALERT_REGION', 'Global')
    
    # 2. Check if API Key exists
    if not api_key:
        print("Collector: OWM API Key missing in System Settings. Skipping flood check.")
        return

    # 3. Select target list based on region
    target_cities = CITIES_DB.get(current_region, CITIES_DB['Global'])
    print(f"Collector: Checking for flood risk in {len(target_cities)} cities ({current_region} list)...")

    for city in target_cities:
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={city['lat']}&lon={city['lon']}&appid={api_key}&units=metric"
            response = requests.get(url)
            data = response.json()
            
            # Get Rain Data
            rain_last_hour = data.get('rain', {}).get('1h', 0)
            
            if rain_last_hour >= RAIN_THRESHOLD_MM_PER_HOUR:
                event_id = f"flood-risk-{city['name'].lower()}-{int(time.time())}"
                
                if not is_alert_already_sent(event_id):
                    message = f"High Flood Risk Alert for {city['name']}: Rainfall of {rain_last_hour}mm/hr detected. Immediate action required."
                    save_alert_to_db(event_id, 'OpenWeatherMap', city['name'], "High", message)
                    
        except Exception as e:
            print(f"ERROR checking flood risk for {city['name']}: {e}")

# --- 7. SCHEDULER SETUP ---
print("Starting Geospatial Data Collector (Production Mode)... Press Ctrl+C to exit.")
scheduler = BlockingScheduler()

# Real-world intervals
# scheduler.add_job(check_earthquakes, 'interval', minutes=5)
# scheduler.add_job(check_floods, 'interval', minutes=15)

#Demo Mode: Faster intervals for live presentation
scheduler.add_job(check_earthquakes, 'interval', seconds=45)
scheduler.add_job(check_floods, 'interval', seconds=75)

scheduler.start()


from flask import Flask, render_template, redirect, url_for, request, flash
import sqlite3
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify


app = Flask(__name__)
# IMPORTANT: Change this key in a real application!
app.config['SECRET_KEY'] = 'a_secure_random_string_for_suraksha_setu' 

def get_db_connection():
    """Creates a connection to the SQLite database."""
    conn = sqlite3.connect('database/database.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_system_setting(setting_name):
    """Fetches a single setting from the database."""
    conn = get_db_connection()
    setting = conn.execute("SELECT setting_value FROM system_settings WHERE setting_name = ?", (setting_name,)).fetchone()
    conn.close()
    return setting['setting_value'] if setting else None

# --- CONTEXT PROCESSOR ---
# This function runs before every single page render and makes the sender_email available to ALL templates.
@app.context_processor
def inject_global_data():
    """Injects the sender email into the global template context."""
    try:
        sender_email = get_system_setting('SENDER_EMAIL')
    except Exception:
        # Fails safely if DB/table doesn't exist yet (e.g., first run)
        sender_email = None 
    return dict(sender_email=sender_email)

# =======================================================
# 1. MAIN MAP DASHBOARD
# =======================================================
@app.route('/')
@app.route('/dashboard')
def dashboard():
    """The main monitoring map page."""
    return render_template('dashboard.html')

# =======================================================
# 2. ALERTS DASHBOARD (Approve/View History)
# =======================================================
@app.route('/alerts_dashboard')
def alerts_dashboard():
    """Shows a history of all pending, approved, and sent alerts."""
    conn = get_db_connection()
    alerts = conn.execute("SELECT * FROM alerts ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('alerts_dashboard.html', alerts=alerts)

@app.route('/approve/<int:alert_id>', methods=['POST'])
def approve_alert(alert_id):
    """Updates an alert's status from 'Pending' to 'Approved'."""
    conn = get_db_connection()
    conn.execute("UPDATE alerts SET status = 'Approved' WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    flash(f"Alert ID {alert_id} approved. Dispatch worker will send it shortly!", "success")
    return redirect(url_for('alerts_dashboard'))


# --- ADD THIS NEW FUNCTION ---
@app.route('/delete_alert/<int:alert_id>', methods=['POST'])
def delete_alert(alert_id):
    """Deletes an alert permanently from the database."""
    conn = get_db_connection()
    conn.execute("DELETE FROM alerts WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    flash(f"Alert ID {alert_id} has been permanently deleted.", "success")
    return redirect(url_for('alerts_dashboard'))
# --- END OF NEW FUNCTION ---


# --- ADD THIS NEW FUNCTION IN THE ALERTS SECTION ---
@app.route('/bulk_delete_alerts', methods=['POST'])
def bulk_delete_alerts():
    """Deletes multiple alerts at once based on a list of IDs."""
    data = request.get_json()
    alert_ids = data.get('ids')

    if not alert_ids:
        return jsonify({'status': 'error', 'message': 'No alert IDs provided.'}), 400

    conn = get_db_connection()
    try:
        # Create a string of placeholders for the SQL query, e.g., (?, ?, ?)
        placeholders = ', '.join(['?'] * len(alert_ids))
        query = f"DELETE FROM alerts WHERE id IN ({placeholders})"
        
        conn.execute(query, alert_ids)
        conn.commit()
        
        flash(f"Successfully deleted {len(alert_ids)} alerts.", "success")
        return jsonify({'status': 'success', 'message': 'Alerts deleted successfully.'})
    except sqlite3.Error as e:
        return jsonify({'status': 'error', 'message': f'Database error: {e}'}), 500
    finally:
        conn.close()
# --- END OF NEW FUNCTION ---

# =======================================================
# 3. AUTHORITY MANAGEMENT
# =======================================================
@app.route('/manage_authorities')
def manage_authorities():
    """Page to view and manage authorities."""
    conn = get_db_connection()
    authorities_list = conn.execute("SELECT * FROM authorities ORDER BY name").fetchall()
    conn.close()
    return render_template('manage_authorities.html', authorities=authorities_list)

@app.route('/add_authority', methods=['POST'])
def add_authority():
    """Handles the form submission for adding a new authority."""
    name = request.form['name']
    contact_type = request.form['contact_type']
    contact_info = request.form['contact_info']
    region = request.form['region']
    if not all([name, contact_type, contact_info, region]):
        flash("All fields are required!", "danger")
    else:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO authorities (name, contact_type, contact_info, region) VALUES (?, ?, ?, ?)",
            (name, contact_type, contact_info, region)
        )
        conn.commit()
        conn.close()
        flash(f"Authority '{name}' added successfully!", "success")
    return redirect(url_for('manage_authorities'))

@app.route('/delete_authority/<int:id>', methods=['POST'])
def delete_authority(id):
    """Deletes an authority from the database."""
    conn = get_db_connection()
    conn.execute("DELETE FROM authorities WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Authority deleted successfully!", "success")
    return redirect(url_for('manage_authorities'))

# =======================================================
# 4. SYSTEM SETTINGS
# =======================================================
@app.route('/settings')
def settings():
    """Displays the system settings page."""
    conn = get_db_connection()
    settings_rows = conn.execute("SELECT * FROM system_settings").fetchall()
    conn.close()
    # Convert the list of rows into a dictionary for easier access in the template
    settings_dict = {row['setting_name']: row['setting_value'] for row in settings_rows}
    
    # Pass the available regions to the template
    regions = ['Global', 'India', 'Telangana']
    
    return render_template('system_settings.html', settings=settings_dict, regions=regions)

@app.route('/save_settings', methods=['POST'])
def save_settings():
    """Saves the settings from the form to the database."""
    conn = get_db_connection()
    try:
        # Loop through all the settings submitted in the form
        for key, value in request.form.items():
            # Use INSERT OR REPLACE (UPSERT) to either create or update the setting
            conn.execute(
                "INSERT OR REPLACE INTO system_settings (setting_name, setting_value) VALUES (?, ?)",
                (key, value)
            )
        conn.commit()
        flash("System settings saved successfully!", "success")
    except sqlite3.Error as e:
        flash(f"Database Error: Could not save settings. {e}", "danger")
    finally:
        conn.close()
    return redirect(url_for('settings'))

# --- ADD THIS FUNCTION TO app.py ---
def get_system_setting(setting_name):
    """Fetches a single setting from the database."""
    conn = get_db_connection()
    setting = conn.execute("SELECT setting_value FROM system_settings WHERE setting_name = ?", (setting_name,)).fetchone()
    conn.close()
    return setting['setting_value'] if setting else None

# @app.context_processor
# def inject_global_data():
#     """Injects the sender email into the global template context."""
#     try:
#         sender_email = get_system_setting('SENDER_EMAIL')
#         # Also inject the helper function itself so it can be called in the template
#         return dict(sender_email=sender_email, get_system_setting=get_system_setting) 
#     except Exception:
#         return dict(sender_email=None, get_system_setting=lambda x: None)


# --- CHANGE THIS BLOCK IN app.py ---
@app.context_processor
def inject_global_data():
    """Injects the sender email and the setting getter into the global template context."""
    try:
        # Fetch the sender email
        sender_email = get_system_setting('SENDER_EMAIL')
        # Inject BOTH the sender_email and the get_system_setting function itself
        return dict(sender_email=sender_email, get_system_setting=get_system_setting) 
    except Exception:
        # Fails safely if DB/table doesn't exist yet (e.g., first run)
        return dict(sender_email=None, get_system_setting=lambda x: None)
    
if __name__ == '__main__':
    app.run(debug=True)
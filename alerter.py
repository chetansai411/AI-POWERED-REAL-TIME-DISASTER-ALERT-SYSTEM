import sqlite3
import time
import smtplib
import ssl
from apscheduler.schedulers.blocking import BlockingScheduler
from twilio.rest import Client

# --- 1. DATABASE AND SETTINGS FUNCTIONS ---
def get_db_connection():
    """Establishes a connection to the database."""
    conn = sqlite3.connect('database/database.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_system_settings():
    """Fetches all settings from the database."""
    print("Alerter: Reading system settings from database...")
    conn = get_db_connection()
    settings_rows = conn.execute("SELECT setting_name, setting_value FROM system_settings").fetchall()
    conn.close()
    settings_dict = {row['setting_name']: row['setting_value'] for row in settings_rows}
    
    if not settings_dict.get('SENDER_EMAIL') or not settings_dict.get('GMAIL_APP_PASSWORD'):
        print("!!! ALERTER CRITICAL WARNING: Email credentials are NOT found in the database. Email sending will fail.")
    else:
        print("Alerter: Email credentials loaded from database successfully.")
        
    return settings_dict

# --- 2. DYNAMIC CONFIGURATION ---
settings = get_system_settings()
SENDER_EMAIL = settings.get('SENDER_EMAIL')
GMAIL_APP_PASSWORD = settings.get('GMAIL_APP_PASSWORD')
TWILIO_ACCOUNT_SID = settings.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = settings.get('TWILIO_AUTH_TOKEN')

# --- 3. TEMPLATE AND SENDING LOGIC ---

def get_severity_color(severity):
    """Helper to return a color based on the severity level."""
    severity = severity.lower()
    if severity in ['severe', 'critical']: return '#dc3545' # Red
    if severity in ['strong', 'high']: return '#ffc107' # Orange
    return '#17a2b8' # Blue/Cyan

def generate_professional_email_body(alert):
    """Creates a structured, professional HTML email body for the alert."""
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .container {{ padding: 20px; border: 1px solid #ddd; border-radius: 8px; max-width: 600px; margin: auto; }}
            .header {{ font-size: 24px; color: #dc3545; font-weight: bold; margin-bottom: 20px; }}
            .alert-box {{ border: 1px solid #eee; padding: 15px; border-radius: 5px; background-color: #f9f9f9; }}
            .severity-tag {{ display: inline-block; padding: 5px 12px; border-radius: 4px; color: white; font-weight: bold; background-color: {get_severity_color(alert['severity'])}; }}
            p {{ line-height: 1.6; }}
            .footer {{ margin-top: 20px; font-size: 12px; color: #777; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">SURAKSHA-SETU: Official Emergency Notification</div>
            <p>Dear Disaster Management Authority,</p>
            <p>A new high-priority disaster alert has been verified by the SURAKSHA-SETU system. Please find the details below:</p>
            <div class="alert-box">
                <p><strong>Severity:</strong> <span class="severity-tag">{alert['severity'].upper()}</span></p>
                <p><strong>Source:</strong> {alert['source']}</p>
                <p><strong>Location:</strong> {alert['location']}</p>
                <p><strong>Details:</strong> {alert['message']}</p>
                <p><strong>Issued At (UTC):</strong> {alert['created_at']}</p>
            </div>
            <p>Please take all necessary precautionary and response actions immediately.</p>
            <div class="footer">
                <p>Regards,<br><strong>SURAKSHA-SETU Alert System (Automated Dispatch)</strong></p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_body

def send_gmail_email(receiver_email, subject, html_body):
    """Uses Python's smtplib to send an email via Gmail with error logging."""
    if not SENDER_EMAIL or not GMAIL_APP_PASSWORD:
        print("Alerter ERROR: Email credentials not configured. Cannot send email.")
        return
    
    message = f"From: SURAKSHA-SETU System <{SENDER_EMAIL}>\r\nTo: {receiver_email}\r\nSubject: {subject}\r\nMIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n{html_body}"
    context = ssl.create_default_context()
    
    try:
        print(f"Alerter: Attempting to send email from '{SENDER_EMAIL}' to '{receiver_email}'...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, receiver_email, message.encode('utf-8'))
        print(f"Alerter: Email successfully sent to {receiver_email}.")
    except Exception as e:
        print(f"Alerter ERROR during email send: {e}")

def send_sms_alert(to_number, body):
    """Placeholder for future SMS functionality."""
    # Check settings just to log correctly
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        print(f"Alerter: INFO: Twilio not configured. SMS to {to_number} was not dispatched.")
        return

    try:
        # Safe local initialization
        local_twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        print(f"Alerter: INFO: SMS functionality is a future enhancement. Alert for {to_number} was not sent by code.")
    except Exception as e:
        print(f"Alerter: ERROR: Could not initialize Twilio client. Error: {e}")

# --- 4. MAIN DISPATCH LOGIC (BI-DIRECTIONAL) ---

def dispatch_alert_to_authority(authority, alert):
    """Dispatches an alert via the correct channel."""
    contact_type = authority['contact_type']
    contact_info = authority['contact_info']
    
    print("-" * 50)
    print(f"Dispatching Alert ID {alert['id']} to {authority['name']} via {contact_type}...")
    
    if contact_type == 'Email':
        html_body = generate_professional_email_body(alert)
        subject = f"[URGENT] {alert['severity'].upper()} ALERT - {alert['location']}"
        send_gmail_email(contact_info, subject, html_body)
    
    elif contact_type == 'SMS':
        simple_body = f"[SURAKSHA-SETU ALERT] {alert['severity'].upper()} - {alert['message']}"
        send_sms_alert(contact_info, simple_body)
    else:
        print(f"Alerter: WARNING: Unknown contact type '{contact_type}'. Skipping dispatch.")

def check_and_dispatch_alerts():
    """Checks for 'Approved' alerts and sends them using smart bi-directional matching."""
    print("Alerter: Checking for approved alerts...")
    conn = get_db_connection()
    approved_alerts = conn.execute("SELECT * FROM alerts WHERE status = 'Approved'").fetchall()
    
    if not approved_alerts:
        conn.close()
        return

    # Fetch ALL authorities once
    all_authorities = conn.execute("SELECT * FROM authorities").fetchall()

    for alert in approved_alerts:
        print(f"\nProcessing Approved Alert ID: {alert['id']} (Location: {alert['location']})...")
        alert_loc_clean = alert['location'].lower().strip()
        
        recipients_found = False
        
        for auth in all_authorities:
            should_send = False
            
            # Rule 1: The "All" region always gets alerts
            if auth['region'] == 'All':
                should_send = True
            
            # Rule 2: Bi-Directional Smart Match
            else:
                # Split authority regions (e.g. "Delhi, Agra") -> ["delhi", "agra"]
                auth_regions_list = [r.strip().lower() for r in auth['region'].split(',')]
                
                for region_item in auth_regions_list:
                    # A. Is Alert Location inside Authority List? (Alert="Agra", Auth="Delhi, Agra")
                    if alert_loc_clean == region_item:
                        should_send = True
                        break
                    
                    # B. Is Authority Region mentioned inside Alert? (Alert="North Delhi", Auth="Delhi")
                    if region_item in alert_loc_clean and len(region_item) > 3:
                        should_send = True
                        break

            if should_send:
                dispatch_alert_to_authority(auth, alert)
                recipients_found = True
                time.sleep(1) # Be polite to the email server

        if not recipients_found:
            print(f"No specific authorities matched for location '{alert['location']}'.")

        conn.execute("UPDATE alerts SET status = 'Sent' WHERE id = ?", (alert['id'],))
        conn.commit()
        print(f"Alert ID {alert['id']} has been processed and marked as 'Sent'.")
        
    conn.close()

# --- 5. SCHEDULER SETUP ---
scheduler = BlockingScheduler()
scheduler.add_job(check_and_dispatch_alerts, 'interval', seconds=30)
print("Starting Alerter Worker (Final Bi-Directional Version)... Press Ctrl+C to exit.")
scheduler.start()
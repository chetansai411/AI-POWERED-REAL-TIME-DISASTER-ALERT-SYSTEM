# AI-POWERED-REAL-TIME-DISASTER-ALERT-SYSTEM
An automated early-warning platform built with Python and Flask that eliminates disaster response latency. It ingests live USGS and OpenWeatherMap data, evaluates earthquake and flood threats via Scikit-Learn, maps hazards with Leaflet.js and NASA GIBS for human-in-the-loop verification, and routes targeted alerts to regional authorities.

![ Banner](https://your-image-url-here.com/banner.png)  <!-- Optional: You can create a simple banner image -->

**Ai powered real time disaster alert system (meaning "Safety Bridge") is a dynamic, B2A (Business-to-Authority) disaster management platform designed to automate and accelerate the communication pipeline between real-time disaster detection and government response.**

This project demonstrates a full-stack application that intelligently monitors global data, uses a custom-trained AI model for analysis, and dispatches targeted alerts to the correct authorities.

---

## 🚀 Key Features

*   **Real-Time Monitoring:** Continuously tracks global earthquakes from the **USGS** and monitors flood risks in a dynamic list of cities using **OpenWeatherMap**.
*   **AI-Powered Severity Prediction:** Utilizes a custom-trained **Decision Tree Classifier (Scikit-Learn)** to analyze seismic data (magnitude, depth) and predict an earthquake's severity ('Moderate', 'Strong', or 'Severe'), moving beyond simple rule-based thresholds.
*   **Dynamic & Configurable Engine:** The entire system is controlled from a web UI. An administrator can change:
    *   **Alert Region:** Focus alerts on "Global", "India", or "Telangana" on the fly.
    *   **API Keys & Credentials:** All external keys (Gmail, OpenWeatherMap) are managed securely from the dashboard, not hardcoded.
*   **Bi-Directional Smart Alert Routing:** An advanced routing logic that understands geographical hierarchy. An alert for a sub-region like **"Rohini, North Delhi"** is automatically routed to the authority registered for **"Delhi"**, ensuring the correct jurisdiction is always notified.
*   **Professional Dispatch System:** Automatically generates and sends professionally formatted **HTML email alerts** with color-coded severity tags to the matched authorities.
*   **Comprehensive Admin Dashboard:** A full-featured control room built with **Flask** for:
    *   Live geospatial visualization on a **NASA satellite map (Leaflet.js)**.
    *   Manual review and approval of AI-generated alerts.
    *   Full CRUD management of authoritative contacts.

---

## 🛠️ Technology Stack

| Category      | Technology                               |
|---------------|------------------------------------------|
| **Backend**   | Python, Flask, APScheduler               |
| **AI/ML**     | Scikit-Learn, Pandas, Joblib             |
| **Frontend**  | HTML5, CSS3, Bootstrap 5, JavaScript     |
| **Mapping**   | Leaflet.js, OpenWeatherMap Tiles, NASA GIBS |
| **Database**  | SQLite                                   |
| **Alerting**  | SMTP (Gmail), Twilio (SMS Placeholder)     |

---

## 🤖 The AI Model

The project's core intelligence for earthquake analysis comes from a custom machine learning model (`model/severity_model.pkl`).

*   **Model Type:** Decision Tree Classifier
*   **Input Features:** `magnitude`, `depth`
*   **Predicted Output:** `severity` (Categorical: 'Moderate', 'Strong', 'Severe')
*   **Training:** The model is trained using the `train_model.py` script on a custom dataset (`earthquake_data.csv`) that contains labeled examples of historical seismic events. This allows the system to make more nuanced predictions than a simple magnitude check.

---

## ⚙️ How It Works (System Flow)

![System Flow Diagram](https://your-image-url-here.com/flowchart.png) <!-- Replace with a link to the diagram image you generate -->

1.  **Collect:** The `collector.py` worker fetches data from APIs based on the current **Alert Region** setting.
2.  **Analyze:** The AI model predicts the severity of earthquakes. A rule-based system checks for flood risks.
3.  **Queue:** Significant events are saved to the database with a **"Pending"** status.
4.  **Verify:** An administrator reviews the pending alert on the **Alerts Dashboard** and clicks **"Approve"**.
5.  **Route:** The `alerter.py` worker detects the "Approved" status and uses **Smart Routing** to find all matching authorities (including the "All" region safety net).
6.  **Dispatch:** The Alerter generates a professional HTML email template and sends it to the identified authorities.
7.  **Log:** The alert is marked as **"Sent"** to prevent duplicate notifications.

---

## 🏁 How to Run

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/your-username/suraksha-setu.git
    cd suraksha-setu
    ```

2.  **Setup Environment:** (Requires Python 3.11)
    ```bash
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Initialize System (Run Once):**
    ```bash
    # Create the database tables
    python init_db.py

    # Train the AI model
    python train_model.py
    ```

4.  **Launch Services (in 3 separate terminals):**
    *   **Terminal 1 (Web Server):** `flask run`
    *   **Terminal 2 (Alerter):** `python alerter.py`
    *   **Terminal 3 (Collector):** `python collector.py`

5.  **Configure and Use:**
    *   Open your browser to `http://127.0.0.1:5000`.
    *   Navigate to **System Settings** to enter your API Keys and choose an Alert Region.
    *   Navigate to **Manage Authorities** to add recipient contacts.
    *   Monitor the **Alerts Dashboard** for incoming events.

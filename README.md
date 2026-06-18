# Cloud-Based Data Redundancy Removal System

A premium cloud computing dashboard engineered to optimize cloud database storage by automatically identifying, validating, and blocking duplicate data entries before they consume cloud resources.

## 📊 Project Architecture & Core Logic
The system works on a double-layer redundancy prevention architecture:
1. **Cryptographic Signatures (SHA-256):** Every incoming payload is instantly normalized and converted into a unique 64-character hash.
2. **Database Integrity Shield:** The SQLite database utilizes a `UNIQUE` constraint on the hash column. If a duplicate string is pushed, the database triggers an `IntegrityError` which our Flask backend gracefully catches, updates the "Duplicates Blocked" counter, and alerts the user.

## 🚀 Key Features
- **Modern Analytics Dashboard:** Real-time counter cards showing Total Requests, Unique Rows, and Blocked Duplicates.
- **Live Search Console:** Instant client-side JavaScript filtering to query data logs seamlessly without reloading.
- **Data Lifecycle Control:** Integrated secure deletion feature to manage saved database payloads.
- **Premium Glassmorphic UI:** Built with a dark blue-black gradient theme optimized for presentation demos.

## 🛠️ Technology Stack
- **Framework:** Python Flask
- **Database Engine:** SQLite3
- **Frontend Stack:** HTML5, CSS3, Vanilla JavaScript

## 💻 Setup & Execution

1. **Install Dependencies:**
   ```bash
   python -m pip install flask
   Launch Server:
2. **Launch Server:**
   ```bash
   python app.py
3. **Open your browser and navigate to:**
   ```bash
   http://127.0.0.1:5000

Developed for the CodeAlpha Cloud Computing Internship Domain.

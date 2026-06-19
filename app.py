from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3
import hashlib

app = Flask(__name__)

# Static counters to track app session stats (Total blocked duplicates)
# database mein store karne ke bajaye hum isko global variable mein rakh rahe hain
STATS = {
    "blocked_count": 0
}

def init_db():
    conn = sqlite3.connect('cloud_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS unique_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            data_hash TEXT UNIQUE NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def generate_hash(text):
    return hashlib.sha256(text.strip().lower().encode()).hexdigest()

def get_all_records():
    conn = sqlite3.connect('cloud_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, content, data_hash FROM unique_records ORDER BY id DESC")
    records = cursor.fetchall()
    conn.close()
    return records

# Advanced UI with Analytics, Search, and Delete operations
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cloud Redundancy Control Panel</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            color: #f8fafc;
            padding: 40px 20px;
        }
        .container {
            width: 100%;
            max-width: 750px;
            background: rgba(30, 41, 59, 0.7);
            padding: 35px;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            margin-bottom: 25px;
        }
        h2 { font-size: 26px; text-align: center; color: #38bdf8; font-weight: 600; margin-bottom: 5px;}
        p.subtitle { text-align: center; color: #94a3b8; font-size: 13px; margin-bottom: 25px; }
        
        /* Stats Cards Styling */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-bottom: 25px;
        }
        .stat-card {
            background: rgba(15, 23, 42, 0.6);
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }
        .stat-card h4 { font-size: 12px; color: #94a3b8; text-transform: uppercase; margin-bottom: 5px; }
        .stat-card p { font-size: 22px; font-weight: 700; color: #f8fafc; }
        .stat-card.blocked p { color: #f43f5e; }
        .stat-card.unique p { color: #10b981; }

        textarea {
            width: 100%;
            height: 90px;
            background: #0f172a;
            border: 2px solid #334155;
            border-radius: 8px;
            padding: 12px;
            color: #fff;
            font-size: 15px;
            resize: none;
            outline: none;
            transition: all 0.3s ease;
        }
        textarea:focus { border-color: #38bdf8; box-shadow: 0 0 10px rgba(56, 189, 248, 0.2); }
        
        button.btn-submit {
            margin-top: 12px;
            width: 100%;
            background: linear-gradient(90deg, #2563eb, #0284c7);
            color: white;
            border: none;
            padding: 12px;
            font-size: 15px;
            font-weight: 600;
            border-radius: 8px;
            cursor: pointer;
            transition: transform 0.2s, opacity 0.2s;
        }
        button.btn-submit:hover { transform: translateY(-1px); opacity: 0.9; }
        
        .response-card {
            background: rgba(15, 23, 42, 0.85);
            padding: 15px;
            border-radius: 10px;
            border-left: 5px solid;
            margin-bottom: 20px;
        }
        .success { border-left-color: #10b981; }
        .error { border-left-color: #ef4444; }

        /* Search & Table Section */
        .ledger-container {
            width: 100%;
            max-width: 750px;
            background: rgba(15, 23, 42, 0.6);
            border-radius: 14px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            padding: 25px;
            box-shadow: 0 10px 20px rgba(0,0,0,0.3);
        }
        .ledger-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            flex-wrap: wrap;
            gap: 10px;
        }
        h3.ledger-title { font-size: 18px; color: #38bdf8; }
        input.search-bar {
            background: #0f172a;
            border: 1px solid #334155;
            padding: 8px 15px;
            border-radius: 20px;
            color: #fff;
            font-size: 13px;
            outline: none;
            width: 220px;
            transition: all 0.3s ease;
        }
        input.search-bar:focus { border-color: #38bdf8; }

        .table-wrapper { max-height: 250px; overflow-y: auto; }
        table { width: 100%; border-collapse: collapse; text-align: left; font-size: 14px; }
        th, td { padding: 12px; border-bottom: 1px solid #334155; }
        th { color: #94a3b8; font-weight: 600; text-transform: uppercase; font-size: 11px; }
        td.hash-cell { font-family: monospace; color: #64748b; font-size: 12px; }
        
        .btn-delete {
            background: rgba(244, 63, 94, 0.2);
            color: #f43f5e;
            border: 1px solid rgba(244, 63, 94, 0.4);
            padding: 4px 10px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 12px;
            text-decoration: none;
            transition: all 0.2s;
        }
        .btn-delete:hover { background: #f43f5e; color: white; }
        .no-data { text-align: center; color: #64748b; padding: 20px 0; }
    </style>
    <script>
        // Live frontend client-side search logic
        function filterData() {
            let input = document.getElementById('searchQuery').value.toLowerCase();
            let rows = document.querySelectorAll('.data-row');
            rows.forEach(row => {
                let content = row.querySelector('.content-cell').innerText.toLowerCase();
                if(content.includes(input)) {
                    row.style.display = "";
                } else {
                    row.style.display = "none";
                }
            });
        }
    </script>
</head>
<body>

    <div class="container">
        <h2>Cloud Computing Operations</h2>
        <p class="subtitle">Data Redundancy Removal & Verification Console</p>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h4>Total Requests</h4>
                <p>{{ records|length + stats.blocked_count }}</p>
            </div>
            <div class="stat-card unique">
                <h4>Unique Saved</h4>
                <p>{{ records|length }}</p>
            </div>
            <div class="stat-card blocked">
                <h4>Duplicates Blocked</h4>
                <p>{{ stats.blocked_count }}</p>
            </div>
        </div>

        {% if msg %}
            <div class="response-card {% if 'Success' in msg %}success{% else %}error{% endif %}">
                <strong style="color: {% if 'Success' in msg %}#10b981{% else %}#ef4444{% endif %}; display:block; margin-bottom: 3px;">
                    {% if 'Success' in msg %}✓ Action Allowed{% else %}⚠ Duplicate Blocked{% endif %}
                </strong>
                <p style="color: #cbd5e1; font-size: 13.5px;">{{ msg }}</p>
            </div>
        {% endif %}

        <form action="/add-data" method="POST">
            <textarea name="content" placeholder="Enter transaction data, strings, or payload logs..." required></textarea>
            <button type="submit" class="btn-submit">Analyze & Push to Cloud DB</button>
        </form>
    </div>

    <div class="ledger-container">
        <div class="ledger-header">
            <h3 class="ledger-title">📦 Verified Cloud Database Ledger</h3>
            <input type="text" id="searchQuery" class="search-bar" onkeyup="filterData()" placeholder="🔍 Live search logs...">
        </div>
        
        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        <th style="width: 8%;">ID</th>
                        <th style="width: 47%;">Stored Content</th>
                        <th style="width: 30%;">SHA-256 Signature</th>
                        <th style="width: 15%; text-align: center;">Action</th>
                    </tr>
                </thead>
                <tbody>
                    {% if records %}
                        {% for row in records %}
                            <tr class="data-row">
                                <td>{{ row[0] }}</td>
                                <td class="content-cell" style="color: #e2e8f0; font-weight: 500;">{{ row[1] }}</td>
                                <td class="hash-cell" title="{{ row[2] }}">{{ row[2][:16] }}...</td>
                                <td style="text-align: center;">
                                    <a href="/delete/{{ row[0] }}" class="btn-delete">Delete</a>
                                </td>
                            </tr>
                        {% endfor %}
                    {% else %}
                        <tr>
                            <td colspan="4" class="no-data">Cloud database is empty. No unique logs parsed.</td>
                        </tr>
                    {% endif %}
                </tbody>
            </table>
        </div>
    </div>

</body>
</html>
'''

@app.route('/', methods=['GET'])
def home():
    records = get_all_records()
    return render_template_string(HTML_TEMPLATE, records=records, stats=STATS)

@app.route('/add-data', methods=['POST'])
def add_data():
    content = request.form.get('content')
    if not content:
        return redirect(url_for('home'))
    
    content_hash = generate_hash(content)
    conn = sqlite3.connect('cloud_data.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO unique_records (content, data_hash) VALUES (?, ?)", (content, content_hash))
        conn.commit()
        message = "Success: Data signature verified. New unique record added to cloud repository."
    except sqlite3.IntegrityError:
        # Increment duplicate counter when unique constraint fails
        STATS["blocked_count"] += 1
        message = "Error: Optimization failure! This exact string sequence exists. Entry rejected."
    finally:
        conn.close()
        
    records = get_all_records()
    return render_template_string(HTML_TEMPLATE, msg=message, records=records, stats=STATS)

@app.route('/delete/<int:id>', methods=['GET'])
def delete_record(id):
    conn = sqlite3.connect('cloud_data.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM unique_records WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    import os
    # Render hamesha PORT environment variable provide karta hai
    # Agar na mile (jaise local pc par) to default 5000 use hoga
    cloud_port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=cloud_port, debug=False)
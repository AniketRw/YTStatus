from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import pyodbc
import os
from dotenv import load_dotenv

app = FastAPI()

# 🔐 SQL CONFIG (update kar)
load_dotenv()
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={os.getenv('DB_SERVER')};"
    f"DATABASE={os.getenv('DB_NAME')};"
    f"UID={os.getenv('DB_USER')};"
    f"PWD={os.getenv('DB_PASSWORD')};"
    "Encrypt=yes;TrustServerCertificate=no;"
)

# ✅ API - Dashboard Data
@app.get("/dashboard")
def get_dashboard():
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM vwTempYT2019_Dashboard")
        columns = [col[0] for col in cursor.description]

        data = []
        for row in cursor.fetchall():
            data.append(dict(zip(columns, row)))

        conn.close()
        return data

    except Exception as e:
        return {"error": str(e)}

# 🌐 UI Page (Manager sathi)
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Live Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            body {
                font-family: Arial;
                text-align: center;
                background: #f4f4f4;
                margin: 0;
            }

            h2 {
                background: #333;
                color: white;
                padding: 12px;
                margin: 0;
            }

            .info {
                margin: 10px;
                font-size: 16px;
            }

            table {
                border-collapse: collapse;
                width: 95%;
                margin: auto;
                background: white;
            }

            th, td {
                padding: 10px;
                border: 1px solid #ddd;
                font-size: 14px;
            }

            th {
                background: #007bff;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }

            .big {
                font-size: 18px;
                font-weight: bold;
            }

            .red {
                color: red;
                font-weight: bold;
            }

            .green {
                color: green;
                font-weight: bold;
            }

            .loading {
                font-size: 18px;
                color: #555;
                padding: 20px;
            }

            .error {
                color: red;
                font-weight: bold;
                padding: 20px;
            }
        </style>
    </head>

    <body>

    <h2>📊 Live Dashboard</h2>

    <div class="info">
        Total Records: <span id="count">0</span>
    </div>

    <table>
        <thead>
            <tr>
                <th>Software</th>
                <th>YTCount</th>
                <th>Total</th>
                <th>NonAMC</th>
                <th>AMC</th>
            </tr>
        </thead>
        <tbody id="data">
            <tr><td colspan="5" class="loading">Loading data...</td></tr>
        </tbody>
    </table>

    <script>
        async function loadData() {
            try {
                let res = await fetch('/dashboard');

                if (!res.ok) {
                    throw new Error("Server error");
                }

                let data = await res.json();

                let rows = "";

                if (data.length === 0) {
                    rows = `<tr><td colspan="5">No data found</td></tr>`;
                } else {
                    data.forEach(x => {
                        rows += `
                        <tr>
                            <td>${x.SoftwareName}</td>
                            <td class="big">${x.YTCount}</td>
                            <td>${x.TotalCount}</td>
                            <td class="red">${x.NonAMC}</td>
                            <td class="green">${x.AMC}</td>
                        </tr>`;
                    });
                }

                document.getElementById("data").innerHTML = rows;
                document.getElementById("count").innerText = data.length;

            } catch (err) {
                document.getElementById("data").innerHTML =
                    `<tr><td colspan="5" class="error">Error loading data</td></tr>`;
            }
        }

        // 🔄 Auto refresh every 5 sec
        setInterval(loadData, 5000);

        // 🚀 First load
        loadData();
    </script>

    </body>
    </html>
    """
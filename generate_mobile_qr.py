import qrcode
import socket
import segno

def get_local_ip():
    """Get the local IP address of this machine"""
    try:
        # Create a socket to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

# Get local IP
local_ip = get_local_ip()
port = "8000"

# Create URLs for different pages
base_url = f"http://{local_ip}:{port}"
urls = {
    "Home/Login": f"{base_url}/",
    "Register": f"{base_url}/register/",
    "Dashboard": f"{base_url}/dashboard/",
    "View Lands": f"{base_url}/viewland/",
}

print(f"\n{'='*60}")
print(f"LAND REGISTRATION SYSTEM - MOBILE TESTING")
print(f"{'='*60}\n")
print(f"Your Local IP: {local_ip}")
print(f"Base URL: {base_url}\n")

# Generate QR codes for each page
for page_name, url in urls.items():
    qr_filename = f"static/qr_codes/mobile_test_{page_name.lower().replace('/', '_').replace(' ', '_')}.png"
    
    # Create QR code using segno
    qr = segno.make(url, error='h')
    qr.save(qr_filename, scale=10, border=2)
    
    print(f"[OK] Generated QR for {page_name}: {qr_filename}")

# Generate main QR code for home page
main_qr = segno.make(base_url, error='h')
main_qr.save("MOBILE_TESTING_QR.png", scale=15, border=3)

print(f"\n[SUCCESS] Main QR Code saved as: MOBILE_TESTING_QR.png")
print(f"\n{'='*60}")
print(f"INSTRUCTIONS FOR TEAM MEMBERS:")
print(f"{'='*60}")
print(f"1. Ensure your mobile is on the SAME WiFi network")
print(f"2. Scan the QR code (MOBILE_TESTING_QR.png)")
print(f"3. The application will open in your mobile browser")
print(f"4. Test all features: Login, Register, Add Land, etc.")
print(f"\n[IMPORTANT] Keep the Django server running!")
print(f"   Command: python manage.py runserver 0.0.0.0:8000")
print(f"{'='*60}\n")

# Create HTML instruction page
html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mobile Testing - Land Registration System</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .card {{
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }}
        .qr-container {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .badge-custom {{
            font-size: 0.9rem;
            padding: 8px 15px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-lg-8">
                <div class="card">
                    <div class="card-header bg-primary text-white text-center">
                        <h2 class="mb-0">📱 Mobile Testing Portal</h2>
                        <p class="mb-0 mt-2">Land Registration System</p>
                    </div>
                    <div class="card-body p-4">
                        
                        <!-- Main QR Code -->
                        <div class="qr-container mb-4">
                            <h4 class="text-primary mb-3">🎯 Scan to Access Application</h4>
                            <img src="/static/../MOBILE_TESTING_QR.png" alt="Main QR Code" class="img-fluid" style="max-width: 300px;">
                            <div class="mt-3">
                                <span class="badge bg-success badge-custom">{base_url}</span>
                            </div>
                        </div>

                        <!-- Instructions -->
                        <div class="alert alert-info">
                            <h5 class="alert-heading">📋 Testing Instructions</h5>
                            <ol class="mb-0">
                                <li>Ensure your mobile device is on the <strong>same WiFi network</strong></li>
                                <li>Open your camera app or QR scanner</li>
                                <li>Scan the QR code above</li>
                                <li>The application will open in your mobile browser</li>
                                <li>Test all features and report any issues</li>
                            </ol>
                        </div>

                        <!-- Quick Access Links -->
                        <div class="row mt-4">
                            <div class="col-12">
                                <h5 class="mb-3">🔗 Quick Access Pages</h5>
                            </div>
                            <div class="col-md-6 mb-3">
                                <div class="card bg-light">
                                    <div class="card-body text-center">
                                        <img src="/static/qr_codes/mobile_test_homelogin.png" alt="Home QR" style="width: 150px;">
                                        <h6 class="mt-2">Home/Login</h6>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6 mb-3">
                                <div class="card bg-light">
                                    <div class="card-body text-center">
                                        <img src="/static/qr_codes/mobile_test_register.png" alt="Register QR" style="width: 150px;">
                                        <h6 class="mt-2">Register</h6>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6 mb-3">
                                <div class="card bg-light">
                                    <div class="card-body text-center">
                                        <img src="/static/qr_codes/mobile_test_dashboard.png" alt="Dashboard QR" style="width: 150px;">
                                        <h6 class="mt-2">Dashboard</h6>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6 mb-3">
                                <div class="card bg-light">
                                    <div class="card-body text-center">
                                        <img src="/static/qr_codes/mobile_test_view_lands.png" alt="View Lands QR" style="width: 150px;">
                                        <h6 class="mt-2">View Lands</h6>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <!-- Test Credentials -->
                        <div class="alert alert-warning mt-4">
                            <h5 class="alert-heading">🔑 Test Credentials</h5>
                            <p class="mb-2"><strong>Create a new account via DigiLocker verification</strong></p>
                            <p class="mb-0"><small>Or use existing accounts from your database</small></p>
                        </div>

                        <!-- Technical Info -->
                        <div class="card bg-dark text-white mt-4">
                            <div class="card-body">
                                <h6>⚙️ Technical Information</h6>
                                <p class="mb-1"><strong>Local IP:</strong> {local_ip}</p>
                                <p class="mb-1"><strong>Port:</strong> {port}</p>
                                <p class="mb-1"><strong>Base URL:</strong> {base_url}</p>
                                <p class="mb-0"><strong>Server Status:</strong> <span class="badge bg-success">Running</span></p>
                            </div>
                        </div>

                        <!-- Features to Test -->
                        <div class="mt-4">
                            <h5>✅ Features to Test on Mobile</h5>
                            <div class="row">
                                <div class="col-md-6">
                                    <ul>
                                        <li>DigiLocker Verification</li>
                                        <li>User Registration/Login</li>
                                        <li>Add Land (with photos)</li>
                                        <li>View Lands on Map</li>
                                        <li>MetaMask Integration</li>
                                    </ul>
                                </div>
                                <div class="col-md-6">
                                    <ul>
                                        <li>Video Call Feature</li>
                                        <li>QR Code Scanning</li>
                                        <li>Land Request Flow</li>
                                        <li>Dashboard Charts</li>
                                        <li>Responsive UI/UX</li>
                                    </ul>
                                </div>
                            </div>
                        </div>

                    </div>
                    <div class="card-footer text-center text-muted">
                        <small>🚀 Land Registration System v1.0 | Blockchain Technology</small>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""

with open("MOBILE_TESTING.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"[FILE] Testing page created: MOBILE_TESTING.html")
print(f"   Open this file in your browser to see all QR codes\n")

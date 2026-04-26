# Mobile Access Troubleshooting Guide

## Issue: Mobile Cannot Access Application

### Quick Checklist:

1. **Server Running with Correct Host?**
   - ✅ MUST use: `python manage.py runserver 0.0.0.0:8000`
   - ❌ NOT: `python manage.py runserver` (only localhost)
   
2. **Same WiFi Network?**
   - Computer and mobile MUST be on the same WiFi
   - Check WiFi name on both devices
   
3. **Firewall Blocking?**
   - Windows Firewall might block incoming connections
   - Try temporarily disabling firewall for testing

4. **Correct IP Address?**
   - Your IP: 192.168.31.89
   - Test from computer browser: http://192.168.31.89:8000
   - If that doesn't work, IP might have changed

---

## Step-by-Step Fix:

### Step 1: Stop Current Server
Press `Ctrl+C` in the terminal running Django

### Step 2: Restart with Network Access
```bash
python manage.py runserver 0.0.0.0:8000
```

You should see:
```
Starting development server at http://0.0.0.0:8000/
```

### Step 3: Allow Firewall Access
When Windows Firewall popup appears:
- ✅ Check "Private networks"
- ✅ Click "Allow access"

### Step 4: Test from Computer First
Open browser on your computer and visit:
```
http://192.168.31.89:8000
```

If this works, mobile should work too!

### Step 5: Test from Mobile
1. Ensure mobile is on same WiFi
2. Scan QR code
3. Should open: http://192.168.31.89:8000

---

## Alternative: Check Your Current IP

Your IP might have changed. Run this to check:

```bash
ipconfig
```

Look for "IPv4 Address" under your WiFi adapter.
If it's different from 192.168.31.89, regenerate QR codes:

```bash
python generate_mobile_qr.py
```

---

## Still Not Working?

### Test 1: Ping from Mobile
On mobile browser, try visiting:
```
http://192.168.31.89:8000
```

**If you see "This site can't be reached":**
- Firewall is blocking
- Wrong network
- Server not running with 0.0.0.0

**If you see Django error page:**
- ✅ Connection works!
- Issue is with Django settings

### Test 2: Check Django ALLOWED_HOSTS

Edit `settings.py`:
```python
ALLOWED_HOSTS = ['*']  # Allow all hosts for testing
```

Restart server.

---

## Common Errors:

### Error: "Invalid HTTP_HOST header"
**Fix:** Add your IP to ALLOWED_HOSTS in settings.py
```python
ALLOWED_HOSTS = ['127.0.0.1', 'localhost', '192.168.31.89', '*']
```

### Error: "Connection refused"
**Fix:** Server not running with 0.0.0.0:8000

### Error: "Timeout"
**Fix:** Firewall blocking or wrong WiFi network

---

## Quick Test Command:

Run this on your computer to verify server is accessible:
```bash
curl http://192.168.31.89:8000
```

If you get HTML response, server is working!

---

**Need Help?**
1. Check server terminal for errors
2. Verify IP address hasn't changed
3. Ensure firewall allows Python
4. Confirm both devices on same WiFi

# 📱 Mobile App Network Connection Guide

## 🎯 **Why Same WiFi is Required**

Your AquaVision app architecture works like this:
```
Mobile App → WiFi Network → Laptop (Backend Server) → Database
```

### **Current Setup:**
- **Backend API:** Running on `http://192.168.137.43:5000`
- **ML Service:** Running on `http://192.168.137.43:5001`
- **Mobile App:** Needs to connect to these local IP addresses

---

## ✅ **Required Connection Steps**

### **1. Connect Both Devices to Same WiFi**
- **Laptop:** Connect to your home/office WiFi
- **Mobile Phone:** Connect to the **exact same WiFi network**

### **2. Check Network Configuration**
- Both devices must be on the same subnet (192.168.x.x)
- No guest network or isolated networks
- No VPN running on either device

---

## 🔧 **Troubleshooting Steps**

### **Step 1: Verify WiFi Connection**
**On Mobile:**
1. Go to Settings → WiFi
2. Ensure connected to same network as laptop
3. Note the IP address (should be 192.168.137.x or similar)

### **Step 2: Test Backend Connectivity**
**On Mobile Browser:**
1. Open Chrome/Safari on your phone
2. Navigate to: `http://192.168.137.43:5000/api/stations`
3. You should see JSON data with station information

### **Step 3: Check Laptop IP Address**
```cmd
ipconfig
```
Look for the WiFi adapter IP address - this should match what's in your Flutter app.

---

## 📋 **Common Network Issues**

### **🚫 Issue: Different Networks**
- **Problem:** Laptop on WiFi, phone on mobile data
- **Solution:** Connect phone to same WiFi as laptop

### **🚫 Issue: Guest Network**
- **Problem:** Phone on guest WiFi (isolated from main network)
- **Solution:** Connect to main WiFi network

### **🚫 Issue: VPN Interference**
- **Problem:** VPN blocking local network access
- **Solution:** Disable VPN temporarily

### **🚫 Issue: Firewall Blocking**
- **Problem:** Windows Firewall blocking ports 5000/5001
- **Solution:** Add firewall exceptions

---

## 🛠️ **Quick Fix Commands**

### **Update IP if Network Changed:**
If your laptop gets a different IP address, update the Flutter app:

```dart
// In lib/services/api_service.dart
static const String baseUrl = 'http://NEW_IP_ADDRESS:5000/api';

// In lib/services/ml_service.dart  
static const String baseUrl = 'http://NEW_IP_ADDRESS:5001';

// In lib/providers/auth_provider.dart
Uri.parse('http://NEW_IP_ADDRESS:5000/api/auth/login')
```

### **Find Current Laptop IP:**
```cmd
ipconfig | findstr "IPv4"
```

---

## ✅ **Verification Steps**

### **1. Test Backend from Mobile Browser**
```
http://LAPTOP_IP:5000/api/stations
```
Should return JSON with station data.

### **2. Test Login API from Mobile Browser**
```
http://LAPTOP_IP:5000/api/auth/login
```
Should show login endpoint (POST only).

### **3. Test ML Service**
```
http://LAPTOP_IP:5001/ml/model/status
```
Should return ML model status.

---

## 🎯 **Mobile App Login Fix**

Once both devices are on the same WiFi:

### **Test Login Credentials:**
- **Username:** `testuser`
- **Password:** `Password123`

### **Expected Behavior:**
1. Mobile app connects to backend
2. Login request succeeds
3. Dashboard loads with station data
4. ML predictions work after model training

---

## 🔄 **Alternative Solutions**

### **Option 1: USB Tethering**
1. Connect phone to laptop via USB
2. Enable USB tethering on phone
3. Backend will be accessible via USB network

### **Option 2: Mobile Hotspot**
1. Create hotspot on phone
2. Connect laptop to phone's hotspot
3. Update IP addresses in Flutter app

### **Option 3: Port Forwarding**
1. Configure router to forward ports 5000/5001
2. Use external IP instead of local IP
3. More complex but works from anywhere

---

## 🚀 **Quick Test**

**From your phone's browser, try this URL:**
```
http://192.168.137.43:5000/api/stations
```

**If it works:** ✅ Network is fine, check app code
**If it fails:** ❌ Network issue, ensure same WiFi

Your mobile app should work perfectly once both devices are on the same network! 📱🌊
# 📱 AquaVision Mobile Installation Guide

## 🎯 **Installation Methods**

### 📲 **Method 1: APK Installation (Recommended)**

#### **Step 1: Build APK**
The release APK is currently building. Once complete, you'll find it at:
```
C:\Users\yuvanshankar\OneDrive\Desktop\SIH\build\app\outputs\flutter-apk\app-release.apk
```

#### **Step 2: Transfer to Phone**
1. **USB Transfer:** Connect phone to PC, copy APK to Downloads folder
2. **Cloud Transfer:** Upload to Google Drive/OneDrive, download on phone
3. **Email:** Send APK as email attachment to yourself
4. **Bluetooth:** Transfer from PC to phone via Bluetooth

#### **Step 3: Install on Android**
1. Open **Settings** → **Security** → Enable **"Install from Unknown Sources"**
2. Open **File Manager** → Navigate to Downloads
3. Tap the **app-release.apk** file
4. Tap **"Install"** → **"Done"**

---

### 🔌 **Method 2: Direct Install via USB**

#### **Requirements:**
- Android phone with **Developer Options** enabled
- **USB Debugging** enabled
- USB cable

#### **Steps:**
1. **Enable Developer Options:**
   - Go to Settings → About Phone
   - Tap "Build Number" 7 times
   - Go back to Settings → Developer Options
   - Enable "USB Debugging"

2. **Connect Phone:**
   ```cmd
   flutter devices
   ```

3. **Install Directly:**
   ```cmd
   flutter install
   ```

---

### 🌐 **Method 3: Web App (No Installation)**

#### **Access via Mobile Browser:**
1. Open mobile browser (Chrome/Firefox)
2. Navigate to: `http://192.168.137.43:3000` (when web server running)
3. Add to home screen for app-like experience

---

## 📋 **Pre-Installation Checklist**

### ✅ **Before Installing:**
- [ ] Android phone (version 5.0+)
- [ ] At least 100MB free storage
- [ ] Internet connection for login/data
- [ ] Phone and PC on same WiFi network

### 🔧 **Backend Requirements:**
- [ ] Backend server running on PC (`192.168.137.43:5000`)
- [ ] ML service running on PC (`192.168.137.43:5001`)
- [ ] Phone connected to same network as PC

---

## 🚀 **Quick Installation Commands**

### **Build APK (Release):**
```cmd
cd C:\Users\yuvanshankar\OneDrive\Desktop\SIH
flutter build apk --release
```

### **Build APK (Debug - Faster):**
```cmd
flutter build apk --debug
```

### **Install on Connected Phone:**
```cmd
flutter install
```

### **Run on Connected Phone:**
```cmd
flutter run
```

---

## 📂 **File Locations**

### **APK Files:**
- **Release APK:** `build/app/outputs/flutter-apk/app-release.apk`
- **Debug APK:** `build/app/outputs/flutter-apk/app-debug.apk`

### **App Size:** ~50-100 MB (includes all features)

---

## 🔧 **Troubleshooting**

### **If APK Won't Install:**
1. Check Android version (minimum 5.0)
2. Clear phone storage space
3. Try debug APK instead of release
4. Disable antivirus temporarily

### **If App Won't Connect:**
1. Ensure phone and PC on same WiFi
2. Check IP address matches current network
3. Verify backend services running
4. Test API connectivity from phone browser

### **Network Issues:**
1. Update IP addresses if network changed
2. Restart backend services
3. Check Windows Firewall settings
4. Verify port 5000 and 5001 accessible

---

## 📱 **App Features on Mobile**

### **Dashboard:**
- ✅ Touch-friendly station selector
- ✅ Responsive water level cards  
- ✅ Interactive trend charts
- ✅ Pull-to-refresh functionality

### **ML Predictions:**
- ✅ Station selection interface
- ✅ Model training controls
- ✅ Prediction visualizations
- ✅ Seasonal forecasting

### **Additional Features:**
- ✅ Multi-language support
- ✅ Voice commands (with permissions)
- ✅ Location services integration
- ✅ Offline data caching
- ✅ Push notifications for alerts

---

## 🎯 **Next Steps**

1. **Wait for APK build to complete**
2. **Transfer APK to your phone**
3. **Install and test the app**
4. **Verify network connectivity**
5. **Login with testuser/Password123**

Your AquaVision groundwater monitoring app will be ready for mobile use! 🌊📱
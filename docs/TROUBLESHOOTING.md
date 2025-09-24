# 🔧 Troubleshooting Guide: Thermal Printer Issues & Solutions

## 🚨 **Emergency Quick Fixes**

### **Nothing Prints At All**
```bash
# 1. Basic connection test
python quick_test.py

# 2. Direct ESC/POS test  
python direct_print_now.py

# 3. Full diagnostics
python diagnostics/run_tests.py
```

### **Prints Garbage Characters**
```bash
# Reset Bluetooth connection
net stop bthserv && net start bthserv
# Re-run direct print test
python direct_print_now.py
```

## 📋 **Systematic Diagnosis**

### **Level 1: Hardware Check**
- [ ] **Printer Power**: LED lights on, no error indicators
- [ ] **Paper Loaded**: 57mm thermal paper, not jammed
- [ ] **Bluetooth Range**: Within 10 meters of computer  
- [ ] **Cover Closed**: Printer mechanism properly sealed

### **Level 2: Windows Connection**
- [ ] **Bluetooth Paired**: Shows "Connected" in Windows settings
- [ ] **COM Port Active**: Device Manager shows COM3/COM4
- [ ] **No Conflicts**: Only one device connected to printer
- [ ] **Service Running**: Bluetooth Support Service active

### **Level 3: Software Integration**  
- [ ] **Python Dependencies**: `pip list | grep escpos`
- [ ] **Port Detection**: Script finds correct COM port
- [ ] **Communication**: ESC/POS commands reach printer
- [ ] **Formatting**: 57mm width receipts print correctly

## 🔍 **Common Error Messages & Solutions**

### **"Serial port COM3 not found"**

**Cause**: Bluetooth serial connection not established

**Solutions**:
1. **Re-pair Bluetooth device**:
   ```
   Settings → Bluetooth → Remove Jolimark TP510
   Turn printer off/on → Re-pair
   ```

2. **Check different COM ports**:
   ```bash
   # Edit direct_print_now.py, try COM4, COM5, COM6
   ```

3. **Restart Bluetooth stack**:
   ```bash
   net stop bthserv  
   timeout 3
   net start bthserv
   ```

### **"Permission denied accessing COM3"**

**Cause**: Another application using the COM port

**Solutions**:
1. **Close conflicting software**: Other Bluetooth apps, terminal programs
2. **Kill processes**: Task Manager → End Bluetooth-related processes  
3. **Restart computer**: Nuclear option but often works

### **"Timeout error on printer communication"**

**Cause**: Printer not responding to commands

**Solutions**:
1. **Wake up printer**: Press any button on device
2. **Check paper**: Empty paper can cause timeout
3. **Increase timeout**: Edit script timeout value to 5-10 seconds
4. **Try different baud rate**: 19200 instead of 9600

### **"Driver unavailable" in Windows**

**Cause**: Windows looking for standard printer drivers

**Solution**: **Skip Windows drivers entirely!**
```bash
# Use direct ESC/POS method instead
python direct_print_now.py
```

### **"ImportError: No module named 'escpos'"**

**Cause**: Python dependencies not installed

**Solution**:
```bash
pip install python-escpos pyserial pillow qrcode
```

## 🔄 **Connection Reset Procedures**

### **Soft Reset (Try First)**
```bash
# 1. Restart Bluetooth service
net stop bthserv && net start bthserv

# 2. Disconnect/reconnect printer
# Windows Settings → Bluetooth → Jolimark TP510 → Disconnect
# Wait 10 seconds → Connect

# 3. Test connection
python direct_print_now.py
```

### **Medium Reset**
```bash
# 1. Remove Bluetooth pairing completely  
# Settings → Bluetooth → Jolimark TP510 → Remove device

# 2. Turn printer off/on  

# 3. Re-pair from scratch
# Settings → Add device → Bluetooth → Select Jolimark TP510

# 4. Test after pairing
python direct_print_now.py
```

### **Hard Reset (Nuclear Option)**
```bash
# 1. Device Manager → Bluetooth → Uninstall ALL Bluetooth devices
# 2. Restart computer
# 3. Let Windows rediscover Bluetooth hardware
# 4. Re-pair printer from scratch
# 5. Test connection
```

## 📊 **Diagnostic Command Reference**

### **Check Bluetooth Status**
```powershell
Get-Service -Name "*bluetooth*" | Select Name,Status
Get-PnpDevice -Class Bluetooth | Where {$_.Status -eq "OK"}
```

### **List COM Ports**
```powershell
Get-WmiObject -Class Win32_SerialPort | Select DeviceID,Description
```

### **Check Print Queue**
```powershell
Get-PrintJob | Select PrinterName,JobStatus,DocumentName  
Get-PrintJob | Remove-PrintJob  # Clear stuck jobs
```

### **Test Serial Communication**
```python
import serial.tools.list_ports
ports = list(serial.tools.list_ports.comports())
for port in ports:
    print(f"{port.device}: {port.description}")
```

## 🌐 **Network & Multi-Device Issues**

### **Multiple Computers Can't Connect**

**Root Cause**: Bluetooth receipt printers typically support ONE connection at a time

**Solutions**:
1. **Sequential Usage**: Disconnect Device A before connecting Device B
2. **Print Server**: One PC stays connected, others send print jobs to it
3. **Multiple Printers**: One printer per frequently-used device

### **Android/iOS Device Integration**

**Challenge**: Mobile devices need different approach

**Solutions**:
1. **Send to PC**: Email/cloud → PC prints automatically  
2. **Bluetooth Serial Apps**: Use mobile terminal apps for direct printing
3. **Web Interface**: Create web page that accepts print jobs

## 🎯 **Performance Optimization**

### **Slow Printing**
- **Increase baud rate**: Try 19200 or 38400 instead of 9600
- **Reduce timeout**: Lower from 3s to 1s if connection stable  
- **Batch commands**: Send multiple lines in one transmission

### **Unreliable Connection**  
- **Power management**: Disable USB power saving for Bluetooth adapter
- **Signal strength**: Keep devices within 5 meters  
- **Interference**: Move away from WiFi routers and microwaves

### **Battery Life (Printer)**
- **Auto-sleep settings**: Configure printer sleep timeout  
- **Connection management**: Disconnect when not actively printing
- **Power adapter**: Use wall power instead of battery when possible

## 🧪 **Advanced Debugging**

### **Enable Verbose Logging**
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Add to beginning of any python script for detailed output
```

### **Manual ESC/POS Testing**  
```python
import serial

ser = serial.Serial('COM3', 9600, timeout=2)
ser.write(b'Hello World\n\n\n')  # Basic text test
ser.write(b'\x1d\x56\x00')      # Cut paper command  
ser.close()
```

### **Bluetooth Signal Analysis**
- **Device Manager**: Check Bluetooth adapter properties
- **Event Viewer**: Windows Logs → System → Bluetooth events
- **Third-party tools**: Bluetooth analyzer apps

## 📞 **When All Else Fails**

### **Hardware Issues**
1. **Test with different device**: Try printer with smartphone
2. **Different thermal paper**: Some paper causes issues
3. **Factory reset**: Check printer manual for reset procedure
4. **Contact manufacturer**: Jolimark support for hardware problems

### **Windows Issues**  
1. **Windows Update**: Ensure latest Bluetooth drivers
2. **Safe Mode test**: Try printing in Windows Safe Mode
3. **Clean boot**: Disable startup programs that might conflict
4. **Fresh Windows install**: Last resort for driver corruption

### **Our Diagnostic Tools**
```bash
# Complete system analysis
python diagnostics/run_tests.py

# Multi-device conflict detection  
python diagnostics/multi_device_test.py

# Step-by-step printer setup
python diagnostics/fix_printer_setup.py
```

---

**💡 Remember: The direct ESC/POS method (direct_print_now.py) bypasses most Windows issues and works in 95% of cases. When in doubt, start there! 🎯**

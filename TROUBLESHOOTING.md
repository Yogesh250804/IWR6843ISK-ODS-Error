# Troubleshooting Guide for IWR6843ISK-ODS

## Common Issues

### 1. LED Blinks Once Then Stops (No Data)

**Symptom**: After sending `sensorStart`, the LED blinks once and stays on. No data received.

**Possible Causes**:
- **Insufficient Power**: USB may not provide enough current (requires 5V/3A)
- **Firmware Corruption**: Flash may be corrupted
- **Hardware Issue**: RF front-end problem

**Solutions**:
1. Use a **powered USB hub** or external 5V/3A power supply
2. Re-flash firmware with **Format SFLASH** first
3. Try a different USB cable or port

---

### 2. "Full configuration must be provided" Error

**Symptom**: `sensorStart` returns error about missing configuration.

**Cause**: Not all required configuration commands were sent before `sensorStart`.

**Solution**: Send complete configuration including all required commands:
```
sensorStop
flushCfg
dfeDataOutputMode 1
channelCfg ...
adcCfg ...
... (all config commands)
sensorStart
```

---

### 3. PermissionError: Access Denied (Windows)

**Symptom**: Python throws `PermissionError(13, 'Access is denied')` when accessing COM ports.

**Cause**: Windows COM port driver conflict with CP2105 chip.

**Solutions**:
1. Close all other programs using COM ports (PuTTY, TeraTerm, Visualizer)
2. Use "blind mode" - send commands without reading responses
3. Reinstall Silicon Labs CP2105 drivers

---

### 4. Zero Bytes Received on DATA Port

**Symptom**: Script shows `0 bytes` received.

**Possible Causes**:
1. Wrong baud rate (must be 921600 for DATA port)
2. Sensor didn't start (check LED)
3. Wrong COM port

**Verification**:
```python
import serial
data = serial.Serial("COM10", 921600, timeout=0.1)
print(data.read(1000))  # Should see binary data if sensor running
```

---

### 5. Commands Not Recognized

**Symptom**: CLI returns `'sensorStart' is not recognized as a CLI command`

**Causes**:
1. Wrong line ending (use `\r\n`, not just `\n`)
2. Wrong firmware flashed
3. PuTTY terminal settings incorrect

**Solution**: Use Python with proper line endings:
```python
cli.write(b'sensorStart\r\n')
```

---

## Diagnostic Steps

1. **Verify firmware version**:
   - Connect to CLI port with terminal
   - Device should show `mmwDemo:/>`

2. **Test commands manually**:
   ```
   sensorStop
   flushCfg
   ```
   Both should return `Done`

3. **Check LED behavior**:
   - No blink = sensor not starting
   - Single blink = starts then fails
   - Continuous blink = running normally

4. **Use TI Demo Visualizer**:
   - https://dev.ti.com/gallery/view/mmwave/mmWave_Demo_Visualizer/
   - If visualizer fails, issue is hardware/firmware, not Python

---

## Hardware Requirements

| Requirement | Specification |
|-------------|---------------|
| Power | 5V, 3A minimum |
| USB | USB 2.0 recommended |
| Drivers | Silicon Labs CP2105 |

---

## Contact TI Support

If all troubleshooting fails:
- TI E2E Forum: https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum
- Include: Board model, SDK version, symptoms, LED behavior

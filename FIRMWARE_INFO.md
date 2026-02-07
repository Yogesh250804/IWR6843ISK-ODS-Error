# Firmware Information

## Required Firmware
**File**: `xwr68xx_mmw_demo.bin`  
**Size**: ~538 KB  
**SDK Version**: mmWave SDK 3.6.2 LTS

## Download Location
The .bin file is NOT included in this repository due to size.

Download from your TI mmWave SDK installation:
```
C:\ti\mmwave_sdk_03_06_02_00-LTS\packages\ti\demo\xwr68xx\mmw\xwr68xx_mmw_demo.bin
```

Or download the SDK from:
https://www.ti.com/tool/MMWAVE-SDK

## Flashing Instructions

1. **Install TI UniFlash**: https://www.ti.com/tool/UNIFLASH

2. **Set Flash Mode**:
   - SOP0 = OFF
   - SOP2 = ON
   - Press RST button

3. **Flash**:
   - Open UniFlash
   - Select IWR6843
   - Load `xwr68xx_mmw_demo.bin`
   - Click "Load Image"

4. **Set Run Mode**:
   - SOP0 = OFF
   - SOP2 = OFF
   - Press RST button

## Verification
After flashing, connect to CLI port (115200 baud).
You should see: `mmwDemo:/>`

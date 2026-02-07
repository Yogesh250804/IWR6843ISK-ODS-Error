# IWR6843ISK-ODS Metal Detection Project

## Hardware
- **Board**: IWR6843ISK-ODS (Texas Instruments mmWave Radar)
- **Firmware**: `xwr68xx_mmw_demo.bin` from mmWave SDK 3.6.2

## Setup

### 1. Flash Firmware
1. Download firmware from: `C:\ti\mmwave_sdk_03_06_02_00-LTS\packages\ti\demo\xwr68xx\mmw\xwr68xx_mmw_demo.bin`
2. Use **UniFlash** to flash the .bin file
3. Set SOP jumpers for flash mode (SOP2=ON), flash, then set to run mode (SOP2=OFF)

### 2. COM Ports
- **CLI Port**: COM9 (115200 baud) - For sending configuration commands
- **DATA Port**: COM10 (921600 baud) - For receiving radar data

### 3. Configuration
Use `xwr68xx_mmw_demo.cfg` to configure the sensor.

## Files

| File | Description |
|------|-------------|
| `metal_detect_robust.py` | Main Python script for metal detection |
| `xwr68xx_mmw_demo.cfg` | Radar configuration file |
| `parser_mmw_demo.py` | TLV packet parser for mmWave demo output |

## Usage

```bash
python metal_detect_robust.py --config xwr68xx_mmw_demo.cfg --cli_port COM9 --data_port COM10
```

## Known Issues

See `TROUBLESHOOTING.md` for common issues and solutions.

## Requirements

```
pip install pyserial numpy
```

## References
- [TI mmWave SDK](https://www.ti.com/tool/MMWAVE-SDK)
- [IWR6843ISK-ODS User Guide](https://www.ti.com/tool/IWR6843ISK-ODS)
- [mmWave Demo Visualizer](https://dev.ti.com/gallery/view/mmwave/mmWave_Demo_Visualizer/)

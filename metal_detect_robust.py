"""
IWR6843 Metal Detection - ROBUST VERSION
Uses proper serial handling to avoid Windows driver issues
"""
import serial
import time
import numpy as np
import argparse

# ---------------- CONFIG ----------------
DEBUG = False
CONFIG_FILE_DEFAULT = "xwr68xx_minimal.cfg"

CLI_BAUD = 115200
DATA_BAUD = 921600

# ---------------- CONSTANTS ----------------
maxBufferSize = 2**15
byteBuffer = np.zeros(maxBufferSize, dtype='uint8')
byteBufferLength = 0

magicWord = np.array([2, 1, 4, 3, 6, 5, 8, 7], dtype='uint8')
word = np.array([1, 256, 65536, 16777216], dtype='uint32')

COOLDOWN_SEC = 1.0


# ---------------- ROBUST SERIAL CONFIG ----------------
def robust_serial_config(cfg_file, cli_port, data_port):
    """Configure sensor using separate open/close to avoid Windows issues."""
    
    print("=" * 50)
    print("  IWR6843 ROBUST CONFIGURATION")
    print("=" * 50)
    
    # Read config file
    print(f"\n[1] Loading config: {cfg_file}")
    with open(cfg_file) as f:
        commands = [l.strip() for l in f if l.strip() and not l.startswith('%')]
    print(f"    Found {len(commands)} commands")
    
    # Phase 1: Send all commands with simple write (no read)
    print(f"\n[2] Opening CLI port {cli_port}...")
    cli = serial.Serial(cli_port, CLI_BAUD, timeout=0.5)
    time.sleep(0.3)
    
    # Clear any garbage
    cli.reset_input_buffer()
    cli.write(b'\r\n')
    time.sleep(0.2)
    cli.reset_input_buffer()
    
    print("[3] Sending configuration (blind mode)...")
    for i, cmd in enumerate(commands):
        # Write command with proper line ending
        cli.write((cmd + '\r\n').encode())
        time.sleep(0.2)  # Give firmware time to process
        
        # Clear receive buffer (don't read responses - causes Windows errors)
        try:
            cli.reset_input_buffer()
        except:
            pass
        
        # Show progress
        marker = ">>>" if cmd == "sensorStart" else "  "
        print(f"  {marker} [{i+1}/{len(commands)}] {cmd}")
    
    print("\n[4] Waiting 2 seconds for sensor to start...")
    time.sleep(2.0)
    
    # Close CLI before opening DATA (critical for Windows!)
    print("[5] Closing CLI port...")
    cli.close()
    time.sleep(0.3)
    
    # Phase 2: Open data port
    print(f"[6] Opening DATA port {data_port}...")
    data = serial.Serial(data_port, DATA_BAUD, timeout=0.1)
    data.reset_input_buffer()
    
    # Quick test for data
    print("[7] Quick data check (2 seconds)...")
    test_data = b""
    start = time.time()
    while time.time() - start < 2.0:
        if data.in_waiting:
            test_data += data.read(data.in_waiting)
        time.sleep(0.05)
    
    frames = test_data.count(bytes(magicWord))
    print(f"    Received: {len(test_data):,} bytes, {frames} frames")
    
    if frames > 0:
        print("\n✅ SENSOR STARTED SUCCESSFULLY!")
    elif len(test_data) > 0:
        print("\n⚠ Data received but no frames detected")
    else:
        print("\n⚠ No data yet - check LED!")
    
    print("=" * 50)
    
    # Re-open CLI for stop command later
    cli = serial.Serial(cli_port, CLI_BAUD, timeout=0.5)
    
    return cli, data


# ---------------- DATA PARSER ----------------
def readAndParseData(DATA):
    global byteBuffer, byteBufferLength

    raw = DATA.read(DATA.in_waiting)
    if len(raw) == 0:
        return 0, {}

    rx = np.frombuffer(raw, dtype='uint8')

    if byteBufferLength + len(rx) < maxBufferSize:
        byteBuffer[byteBufferLength:byteBufferLength + len(rx)] = rx
        byteBufferLength += len(rx)

    # Search for magic word
    possibleIdx = np.where(byteBuffer[:byteBufferLength] == magicWord[0])[0]
    for idx in possibleIdx:
        if idx + 8 > byteBufferLength:
            continue
        if np.all(byteBuffer[idx:idx+8] == magicWord):
            # Align buffer
            if idx > 0:
                byteBuffer[:byteBufferLength - idx] = byteBuffer[idx:byteBufferLength]
                byteBufferLength -= idx

            # Check header
            if byteBufferLength < 48:
                return 0, {}

            totalPacketLen = int(np.dot(byteBuffer[12:16], word))
            if totalPacketLen <= 0 or byteBufferLength < totalPacketLen:
                return 0, {}

            # Extract number of objects from TLV
            numObj = 0
            ranges = []
            
            # Simple parse: look for detected objects TLV
            try:
                # Header is 48 bytes, then TLVs
                tlv_start = 48
                while tlv_start + 8 < totalPacketLen:
                    tlv_type = int(np.dot(byteBuffer[tlv_start:tlv_start+4], word))
                    tlv_len = int(np.dot(byteBuffer[tlv_start+4:tlv_start+8], word))
                    
                    if tlv_type == 1:  # Detected objects
                        if tlv_len > 8:
                            numObj = int(np.dot(byteBuffer[tlv_start+8:tlv_start+10], np.array([1, 256], dtype='uint32')))
                            
                            # Extract ranges (simplified)
                            obj_start = tlv_start + 12
                            for i in range(min(numObj, 10)):
                                if obj_start + 12 <= tlv_start + tlv_len:
                                    x = np.frombuffer(byteBuffer[obj_start:obj_start+4].tobytes(), dtype='float32')[0]
                                    y = np.frombuffer(byteBuffer[obj_start+4:obj_start+8].tobytes(), dtype='float32')[0]
                                    z = np.frombuffer(byteBuffer[obj_start+8:obj_start+12].tobytes(), dtype='float32')[0]
                                    r = np.sqrt(x*x + y*y + z*z)
                                    ranges.append(r)
                                    obj_start += 12
                        break
                    
                    tlv_start += 8 + tlv_len
            except:
                pass

            # Remove processed packet
            byteBuffer[:byteBufferLength - totalPacketLen] = byteBuffer[totalPacketLen:byteBufferLength]
            byteBufferLength -= totalPacketLen

            return 1, {"numObj": numObj, "range": ranges}

    return 0, {}


# ---------------- MAIN ----------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=CONFIG_FILE_DEFAULT)
    parser.add_argument("--cli_port", default="COM9")
    parser.add_argument("--data_port", default="COM10")
    args = parser.parse_args()

    CLI, DATA = robust_serial_config(args.config, args.cli_port, args.data_port)

    print("\n=== Listening for data (Ctrl+C to stop) ===\n")
    frame_count = 0
    last_alert = 0
    last_status = time.time()

    try:
        while True:
            dataOK, detObj = readAndParseData(DATA)

            # Print status every 5 seconds
            if time.time() - last_status > 5.0:
                print(f"[Status] Frames={frame_count} BufferLen={byteBufferLength}")
                last_status = time.time()

            if dataOK:
                frame_count += 1
                numObj = detObj.get("numObj", 0)
                ranges = detObj.get("range", [])

                minRange = np.min(ranges) if len(ranges) else -1
                
                if DEBUG:
                    print(f"Frame={frame_count} Objects={numObj} MinRange={minRange:.2f}m")

                if numObj > 0 and minRange > 0 and minRange < 0.3:
                    if time.time() - last_alert > COOLDOWN_SEC:
                        print(f"\n*** METAL DETECTED at {minRange:.2f}m ***\n")
                        last_alert = time.time()

            time.sleep(0.02)

    except KeyboardInterrupt:
        print("\nStopping...")

    finally:
        try:
            CLI.write(b"sensorStop\r\n")
            time.sleep(0.1)
            CLI.close()
            DATA.close()
        except:
            pass
        print("Done.")


if __name__ == "__main__":
    main()

# full_matlab_receiver.py

import serial
import json
import binascii
import time
from db_utils import get_latest_derived_key
from crypto import decrypt_message
from nonce_manager import update_nonce_from_message

def get_message(identity='BCM', port='COM3', baud=115200, no_load_nonce=False):
    """Get a message from the serial port using the full system"""
    # Initialize state
    current_nonce = 0
    last_received_nonce = 0
    
    # Get key
    key = get_latest_derived_key(identity)
    if key is None:
        return '{"error": "No encryption key available"}'
    
    try:
        # Open serial port
        ser = serial.Serial(port, baud, timeout=1)
        result_json = '{"status": "no_data"}'
        
        # Check if there's data available
        if ser.in_waiting > 0:
            # Read a line
            line = ser.readline()
            if line:
                # Decode line
                line_str = line.decode('utf-8', errors='replace').strip()
                
                # Check if it's a direct encrypted message (format ID 2)
                if line_str.startswith("2,"):
                    encrypted_hex = line_str[2:]  # Skip the '2,' prefix
                    
                    # Decrypt the message
                    decrypted_json = decrypt_message(encrypted_hex, key)
                    if decrypted_json is None:
                        result_json = '{"error": "Failed to decrypt message"}'
                    else:
                        # Parse the JSON
                        message = json.loads(decrypted_json)
                        
                        # Extract fields
                        sender = message.get("n", "unknown")
                        command = message.get("c", "unknown")
                        data = message.get("d", "")
                        nonce = message.get("t", 0)
                        
                        # Update nonce counter
                        new_current, new_last = update_nonce_from_message(
                            nonce, current_nonce, last_received_nonce
                        )
                        
                        # Create result JSON
                        result_json = json.dumps({"n": sender, "c": command, "d": data, "t": nonce})
                else:
                    # Try to find JSON in the line
                    start_idx = line_str.find('{')
                    end_idx = line_str.rfind('}')
                    
                    if start_idx >= 0 and end_idx > start_idx:
                        # Extract what looks like valid JSON
                        potential_json = line_str[start_idx:end_idx+1]
                        try:
                            # Validate JSON
                            json.loads(potential_json)
                            result_json = potential_json
                        except json.JSONDecodeError:
                            result_json = '{"error": "Invalid JSON in message"}'
        
        # Close the serial connection
        ser.close()
        
        return result_json
        
    except serial.SerialException as e:
        error_msg = str(e).replace('"', '\\"')
        return f'{{"error": "Serial error: {error_msg}"}}'
    except Exception as e:
        error_msg = str(e).replace('"', '\\"')
        return f'{{"error": "General error: {error_msg}"}}'
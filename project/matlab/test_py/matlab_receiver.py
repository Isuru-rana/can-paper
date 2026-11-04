# Enhanced matlab_receiver.py with persistent connections and improved error handling

import serial
import json
import binascii
import time
import traceback
from db_utils import get_latest_derived_key
from crypto import decrypt_message
from nonce_manager import update_nonce_from_message, save_nonce_to_file, load_nonce_from_file

def get_message(identity='BCM', port='COM3', baud=115200, no_load_nonce=False):
    """Get a message from the serial port with persistent connection"""
    # Use global variables to persist state between calls
    global ser_connection, key, current_nonce, last_received_nonce, initialized
    
    try:
        # Initialize on first call
        if 'initialized' not in globals():
            print(f"Initializing matlab_receiver with identity={identity}, port={port}, baud={baud}")
            
            # Get encryption key
            key = get_latest_derived_key(identity)
            if key is None:
                print("WARNING: No encryption key available")
                return '{"error": "No encryption key available"}'
            else:
                print(f"Found encryption key: {key.hex()}")
            
            # Initialize nonce counters
            if not no_load_nonce:
                current_nonce, last_received_nonce = load_nonce_from_file(identity)
                print(f"Loaded nonce values: current={current_nonce}, last_received={last_received_nonce}")
            else:
                current_nonce = last_received_nonce = 0
                print("Using default nonce values (0)")
            
            # Open serial port
            try:
                ser_connection = serial.Serial(port, baud, timeout=1)
                print(f"Opened serial port {port} at {baud} baud")
            except serial.SerialException as e:
                print(f"Error opening serial port: {e}")
                return f'{{"error": "Serial port error: {str(e).replace('"', '\\"')}"}}'
            
            initialized = True
            print("Initialization complete")
        
        # Check if serial port is open, reopen if necessary
        if not 'ser_connection' in globals() or not ser_connection.is_open:
            try:
                ser_connection = serial.Serial(port, baud, timeout=1)
                print(f"Reopened serial port {port}")
            except serial.SerialException as e:
                print(f"Error reopening serial port: {e}")
                return f'{{"error": "Serial port error: {str(e).replace('"', '\\"')}"}}'
        
        # Default response if no data
        result_json = '{"status": "no_data"}'
        
        # Check if there's data available
        if ser_connection.in_waiting > 0:
            # Read a line with timeout
            line = ser_connection.readline()
            if line:
                # Decode line
                line_str = line.decode('utf-8', errors='replace').strip()
                
                # Check if it's a direct encrypted message (format ID 2)
                if line_str.startswith("2,"):
                    encrypted_hex = line_str[2:]  # Skip the '2,' prefix
                    
                    # Use your actual decryption function
                    decrypted_json = decrypt_message(encrypted_hex, key)
                    if decrypted_json is None:
                        result_json = '{"error": "Failed to decrypt message"}'
                    else:
                        try:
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
                            
                            # Update our global nonce values
                            current_nonce, last_received_nonce = new_current, new_last
                            
                            # Save nonce periodically (every 10th message)
                            if nonce % 10 == 0:
                                save_nonce_to_file(identity, current_nonce)
                            
                            # Create result JSON
                            result_json = json.dumps({"n": sender, "c": command, "d": data, "t": nonce})
                            print(f"Processed message: {result_json}")
                        except json.JSONDecodeError as e:
                            result_json = f'{{"error": "JSON parsing error: {str(e).replace('"', '\\"')}"}}'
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
                            print(f"Found JSON message: {potential_json[:50]}...")
                        except json.JSONDecodeError:
                            result_json = '{"error": "Invalid JSON in message"}'
        
        return result_json
        
    except Exception as e:
        # Get detailed stack trace for debugging
        error_details = traceback.format_exc()
        print(f"Exception in get_message: {str(e)}\n{error_details}")
        
        # Try to clean up and reset if there's a major error
        try:
            if 'ser_connection' in globals() and ser_connection.is_open:
                ser_connection.close()
                print("Closed serial connection due to error")
        except:
            pass
        
        # Remove initialization flag to force re-initialization on next call
        if 'initialized' in globals():
            del globals()['initialized']
        
        return f'{{"error": "Python error: {str(e).replace('"', '\\"')}"}}'

def cleanup():
    """Clean up resources when Simulink model is stopped"""
    global ser_connection, initialized
    
    try:
        # Close serial port if it's open
        if 'ser_connection' in globals() and ser_connection.is_open:
            ser_connection.close()
            print("Closed serial connection during cleanup")
            
        # Reset initialization flag
        if 'initialized' in globals():
            del globals()['initialized']
            
        print("Cleanup complete")
        return True
    except Exception as e:
        print(f"Error during cleanup: {e}")
        return False
# receiver.py
# Module for receiving and processing data from serial port

import serial
import time
import json
import re
from db_utils import get_latest_derived_key
from message_processor import process_received_message, process_bus_message

def run_receiver(port, baud, identity, current_nonce, last_received_nonce):

    """Run the serial receiver"""
    # Check if we have a key available
    key = get_latest_derived_key(identity)
    if key is None:
        print("WARNING: No encryption key available. Run key exchange first!")
        return current_nonce, last_received_nonce
    else:
        print(f"Found encryption key: {key.hex()}")
    
    try:
        ser = serial.Serial(port, baud, timeout=1)
        print(f"Connected to {port} at {baud} baud")
        print("Listening for incoming data... Press Ctrl+C to exit")
        
        buffer = b""

        while True:
            try:
                # Process incoming data
                if ser.in_waiting > 0:
                    new_data = ser.read(ser.in_waiting)
                    buffer += new_data
                    
                    # Look for complete messages (ending with newline)
                    while b'\n' in buffer:
                        line, buffer = buffer.split(b'\n', 1)
                        try:
                            # Decode line
                            line_str = line.decode('utf-8', errors='replace').strip()
                            
                            # Check if it's a direct encrypted message (format ID 2)
                            if line_str.startswith("2,"):
                                encrypted_hex = line_str[2:]  # Skip the '2,' prefix
                                current_nonce, last_received_nonce = process_received_message(
                                    encrypted_hex, key, identity, current_nonce, last_received_nonce
                                )
                            else:
                                # Look for a valid JSON object in the line
                                start_idx = line_str.find('{')
                                end_idx = line_str.rfind('}')
                                
                                if start_idx >= 0 and end_idx > start_idx:
                                    # Extract what looks like valid JSON
                                    potential_json = line_str[start_idx:end_idx+1]
                                    try:
                                        message_data = json.loads(potential_json)
                                        
                                        # Check if it's a bus message with the format we expect
                                        if "pgn" in message_data and "sender" in message_data and "data" in message_data:
                                            # Process bus message without printing the raw data
                                            current_nonce, last_received_nonce = process_bus_message(
                                                message_data, key, identity, current_nonce, last_received_nonce
                                            )
                                    except json.JSONDecodeError:
                                        # Invalid JSON - ignore silently
                                        pass
                                # Silently ignore any other messages
                                # We don't want to log corrupted messages
                        except Exception as e:
                            # Silently handle any other processing errors
                            pass
                    
                    # Prevent buffer overflow
                    if len(buffer) > 10000:
                        print("Buffer too large, clearing...")
                        buffer = b""
                
                time.sleep(0.01)
                
            except KeyboardInterrupt:
                print("\nStopping...")
                break
            except Exception as e:
                print(f"Error in main loop: {e}")
                time.sleep(1)
    
    except serial.SerialException as e:
        print(f"Error opening serial port: {e}")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Serial connection closed")
        
    return current_nonce, last_received_nonce


def run_receiver_once(port, baud, identity, current_nonce, last_received_nonce):
    """Read and process a single message from the serial port"""
    # Check if we have a key available
    key = get_latest_derived_key(identity)
    if key is None:
        print("WARNING: No encryption key available. Run key exchange first!")
        return current_nonce, last_received_nonce, '{"error": "No encryption key available"}'
    else:
        print(f"Found encryption key: {key.hex()}")
    
    try:
        ser = serial.Serial(port, baud, timeout=1)
        print(f"Connected to {port} at {baud} baud")
        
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
                    try:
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
                            print(f"Processed message: {result_json}")
                            
                            return new_current, new_last, result_json
                    except Exception as e:
                        result_json = f'{{"error": "Message processing error: {str(e)}"}}'
                else:
                    # Try to find JSON in the line
                    start_idx = line_str.find('{')
                    end_idx = line_str.rfind('}')
                    
                    if start_idx >= 0 and end_idx > start_idx:
                        potential_json = line_str[start_idx:end_idx+1]
                        try:
                            # Validate JSON
                            json.loads(potential_json)
                            result_json = potential_json
                        except json.JSONDecodeError:
                            result_json = '{"error": "Invalid JSON in message"}'
        
        # Close the serial connection
        ser.close()
        
        return current_nonce, last_received_nonce, result_json
        
    except serial.SerialException as e:
        error_msg = str(e).replace('"', '\\"')
        return current_nonce, last_received_nonce, f'{{"error": "Serial error: {error_msg}"}}'
    except Exception as e:
        error_msg = str(e).replace('"', '\\"')
        return current_nonce, last_received_nonce, f'{{"error": "General error: {error_msg}"}}'
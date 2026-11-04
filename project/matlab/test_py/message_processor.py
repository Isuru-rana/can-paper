# message_processor.py
# Functions for processing messages

import json
import binascii
from crypto import decrypt_message
from nonce_manager import update_nonce_from_message
from analyzer import analyze_hex_data

def process_received_message(hex_data, key, identity, current_nonce, last_received_nonce):
    """Process a received encrypted message"""
    if key is None:
        print("Cannot process message: No decryption key available")
        return current_nonce, last_received_nonce, '{"error": "No decryption key available"}'
    
    try:
        # Decrypt the message
        decrypted_json = decrypt_message(hex_data, key)
        if decrypted_json is None:
            print(f"Failed to decrypt message: {hex_data[:20]}...")
            print("If this error persists, try reloading the key with '!reload' command")
            return current_nonce, last_received_nonce, '{"error": "Failed to decrypt message"}'
        
        # Parse the JSON
        message = json.loads(decrypted_json)
        
        # Extract fields
        sender = message.get("n", "unknown")
        command = message.get("c", "unknown")
        data = message.get("d", "")
        nonce = message.get("t", 0)
        
        # Update our nonce counter based on received message
        new_current, new_last = update_nonce_from_message(nonce, current_nonce, last_received_nonce)
        
        # Print the complete JSON message in the exact format requested
        json_string = json.dumps({"n": sender, "c": command, "d": data, "t": nonce})
        print(json_string)
        
        return new_current, new_last, json_string  # Return the JSON string
        
    except json.JSONDecodeError as e:
        print(f"Received data is not valid JSON: {decrypted_json}")
        print(f"JSON error: {e}")
        return current_nonce, last_received_nonce, '{"error": "Invalid JSON data"}'
    except Exception as e:
        print(f"Error processing received message: {e}")
        if "decrypted_json" in locals():
            print(f"Partial data: {decrypted_json[:50]}...")
        return current_nonce, last_received_nonce, '{"error": "Processing error"}'

def process_bus_message(message_data, key, identity, current_nonce, last_received_nonce):
    """Process a message received from the bus with embedded encrypted data"""
    try:
        pgn = message_data.get('pgn', 'unknown')
        sender = message_data.get('sender', 'unknown')
        hex_data = message_data.get('data', '')
        
        # Silently process without printing diagnostic info
        
        try:
            # First, try to convert ASCII to bytes
            data_bytes = binascii.unhexlify(hex_data)
            
            # Then convert bytes to ASCII text (which should be the original hex)
            original_hex = data_bytes.decode('ascii', errors='replace')
            
            # Now we have the actual encrypted hex to decrypt
            return process_received_message(original_hex, key, identity, current_nonce, last_received_nonce)
                
        except binascii.Error as e:
            # Try an alternative approach - manual conversion from ASCII to hex
            try:
                # Check if this is an ASCII representation of the original hex string
                if all(c in '0123456789abcdefABCDEF' for c in hex_data.replace(' ', '')):
                    # This is already a hex string - process directly
                    return process_received_message(hex_data, key, identity, current_nonce, last_received_nonce)
                else:
                    # Try to manually decode ASCII to get the original hex
                    # Each pair of ASCII digits represents one original hex digit
                    chunks = [hex_data[i:i+2] for i in range(0, len(hex_data), 2)]
                    original_hex = ''
                    for chunk in chunks:
                        if len(chunk) == 2:
                            try:
                                # Convert the 2-digit ASCII to an byte value, then to char
                                byte_val = int(chunk, 16)
                                original_hex += chr(byte_val)
                            except ValueError:
                                original_hex += '?'
                    
                    return process_received_message(original_hex, key, identity, current_nonce, last_received_nonce)
            except Exception as manual_error:
                return process_received_message(hex_data, key, identity, current_nonce, last_received_nonce)
            
    except Exception as e:
        print(f"Error processing bus message: {e}")
        # Try direct decryption as a last resort
        if 'hex_data' in locals():
            return process_received_message(hex_data, key, identity, current_nonce, last_received_nonce)
    
    return current_nonce, last_received_nonce, '{"error": "Failed to process bus message"}'
            
    except Exception as e:
        print(f"Error processing bus message: {e}")
        # Try direct decryption as a last resort
        if 'hex_data' in locals():
            return process_received_message(hex_data, key, identity, current_nonce, last_received_nonce)
    
    return current_nonce, last_received_nonce
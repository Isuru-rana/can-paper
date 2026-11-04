# sender.py
# Functions for sending encrypted messages

import json
from crypto import encrypt_message

def send_encrypted_message(ser, identity, recipient, command, data, key, current_nonce):
    """Send an encrypted message to the serial bus"""
    if key is None:
        print("Cannot send message: No encryption key available")
        return current_nonce, False
    
    # Create the message JSON
    message = {
        "n": identity,  # sender's name
        "c": command,   # command
        "d": data       # data
    }
    
    # Convert to JSON string
    message_json = json.dumps(message)
    
    print(f"Sending message: {message_json}")
    
    # Encrypt the message (nonce will be added inside encrypt_message)
    encrypted_hex, new_nonce = encrypt_message(message_json, key, current_nonce)
    if encrypted_hex is None:
        print("Failed to encrypt message")
        return current_nonce, False
    
    # Format for serial transmission
    # We're using format ID 2 (for encrypted data)
    serial_msg = f"2,{encrypted_hex}\n"
    
    # Send to serial port
    ser.write(serial_msg.encode('utf-8'))
    ser.flush()
    
    print(f"Sent encrypted message: {encrypted_hex[:20]}...")
    return new_nonce, True
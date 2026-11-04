# crypto.py
# Cryptography functions for encryption and decryption

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import json

def encrypt_message(plain_text, key, current_nonce):
    """Encrypt a message using AES-128 in ECB mode"""
    try:
        # Parse the JSON message
        message_dict = json.loads(plain_text)
        
        # Increment the nonce counter for each message (incrementing is handled by caller)
        new_nonce = current_nonce + 1
        
        # Add the sequential nonce
        message_dict["t"] = new_nonce
        
        # Convert back to JSON string
        plain_text = json.dumps(message_dict)
        
        print(f"Sending with nonce: {new_nonce}")
        
        # Convert to bytes if it's a string
        if isinstance(plain_text, str):
            plain_text = plain_text.encode('utf-8')
            
        # Create cipher
        cipher = AES.new(key, AES.MODE_ECB)
        
        # Pad the data to make it a multiple of 16 bytes (AES block size)
        padded_data = pad(plain_text, AES.block_size)
        
        # Encrypt
        encrypted_data = cipher.encrypt(padded_data)
        
        # Convert to hex for transmission
        hex_data = encrypted_data.hex()
        
        return hex_data, new_nonce
        
    except Exception as e:
        print(f"Encryption error: {e}")
        return None, current_nonce

def decrypt_message(encrypted_hex, key):
    """Decrypt a message using AES-128 in ECB mode"""
    try:
        # Clean the hex string to ensure it's valid hex
        cleaned_hex = ''.join(c for c in encrypted_hex if c.lower() in '0123456789abcdef')
        
        # Make sure we have an even number of hex digits
        if len(cleaned_hex) % 2 != 0:
            cleaned_hex = '0' + cleaned_hex
        
        # Convert hex string to bytes
        encrypted_data = bytes.fromhex(cleaned_hex)
        
        # Create cipher
        cipher = AES.new(key, AES.MODE_ECB)
        
        # Decrypt
        decrypted_padded = cipher.decrypt(encrypted_data)
        
        # Remove padding
        try:
            decrypted_data = unpad(decrypted_padded, AES.block_size)
            
            # Convert to string
            try:
                plain_text = decrypted_data.decode('utf-8')
                return plain_text
            except UnicodeDecodeError:
                # If UTF-8 decoding fails, try Latin-1 as a fallback
                plain_text = decrypted_data.decode('latin-1')
                return plain_text
            
        except ValueError as padding_error:
            print(f"Padding error: {padding_error}. This might indicate incorrect decryption or key.")
            
            # Try to salvage what we can from the decrypted data
            try:
                # Find the last valid JSON character (usually '}')
                last_brace_pos = decrypted_padded.rfind(b'}')
                if last_brace_pos > 0:
                    # Try to parse up to that point
                    potential_json = decrypted_padded[:last_brace_pos+1].decode('utf-8', errors='replace')
                    try:
                        json.loads(potential_json)  # Test if valid JSON
                        print(f"Recovered partial message: {potential_json}")
                        return potential_json
                    except json.JSONDecodeError:
                        pass
            except Exception:
                pass
                
            # Last resort - try to find any readable text
            readable = ''.join(chr(b) if 32 <= b <= 126 else '?' for b in decrypted_padded)
            if any(c.isalpha() for c in readable):
                print(f"Found possibly readable content: {readable[:50]}")
            
            return None
        
    except Exception as e:
        print(f"Decryption error: {e}")
        return None
# db_utils.py
# Database utility functions for key retrieval

import sqlite3

def get_latest_derived_key(identity):
    """Retrieve the latest derived key from the database"""
    try:
        conn = sqlite3.connect(f'key_exchange_{identity}.db')
        c = conn.cursor()
        
        # Get the most recent session with a derived key
        c.execute('''SELECT derived_key 
                    FROM key_exchange_sessions 
                    WHERE derived_key IS NOT NULL 
                    ORDER BY timestamp DESC LIMIT 1''')
        
        result = c.fetchone()
        conn.close()
        
        if result is None:
            print("No derived key found in database!")
            return None
            
        # Convert hex string back to bytes
        key_bytes = bytes.fromhex(result[0])
        
        # For AES-128, we need exactly 16 bytes
        # Since SHA-256 produces 32 bytes, we'll take the first 16 bytes
        return key_bytes[:16]
        
    except Exception as e:
        print(f"Error retrieving derived key: {e}")
        return None
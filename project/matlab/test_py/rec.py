# receiver_main.py
# Standalone receiver application

import argparse
from db_utils import get_latest_derived_key
from nonce_manager import load_nonce_from_file, save_nonce_to_file
from receiver import run_receiver

def main():
    parser = argparse.ArgumentParser(description='Serial Data Receiver')
    parser.add_argument('--identity', '-i', default='BCM', help='Device identity (BCM, PCM, VSM)')
    parser.add_argument('--port', '-p', default='COM3', help='Serial port to use')
    parser.add_argument('--baud', '-b', type=int, default=115200, help='Baud rate')
    parser.add_argument('--no-load-nonce', '-n', action='store_true', help='Do not load nonce from file')
    args = parser.parse_args()

    identity = args.identity
    
    # Initialize nonce counters
    if not args.no_load_nonce:
        current_nonce, last_received_nonce = load_nonce_from_file(identity)
    else:
        current_nonce = 0
        last_received_nonce = 0

    print(f"=== Serial Data Receiver (Device: {identity}) ===")
    print(f"Last received nonce: {last_received_nonce}")
    
    # Run the receiver
    new_current, new_last = run_receiver(
        args.port, args.baud, identity, current_nonce, last_received_nonce
    )
    
    # Save updated nonce values
    save_nonce_to_file(identity, new_current)
    
    return 0

if __name__ == "__main__":
    main()
# simulink_receiver.py

from db_utils      import get_latest_derived_key
from nonce_manager import load_nonce_from_file, save_nonce_to_file
from receiver      import run_receiver_once  # see note below

# You’ll need to write run_receiver_once() in receiver.py:
#    it should read a single line (blocking or with timeout),
#    process it, and return (new_current, new_last, json_string).

def get_message(identity: str='BCM',
                port: str='COM3',
                baud: int=115200,
                no_load_nonce: bool=False):
    """Initialize on first call, then read one message and return its JSON."""
    global key, current_nonce, last_received_nonce, initialized

    if 'initialized' not in globals():
        # one-time setup
        key = get_latest_derived_key(identity)
        if key is None:
            raise RuntimeError("No encryption key; run key exchange first")
        if not no_load_nonce:
            current_nonce, last_received_nonce = load_nonce_from_file(identity)
        else:
            current_nonce = last_received_nonce = 0
        initialized = True

    # call your new single-read function
    current_nonce, last_received_nonce, json_str = run_receiver_once(
        port, baud, identity, current_nonce, last_received_nonce
    )

    save_nonce_to_file(identity, current_nonce)
    return json_str

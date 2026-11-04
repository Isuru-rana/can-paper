# simple_receiver.py
def get_test_message(identity='BCM', port='COM3', baud=115200, no_load_nonce=False):
    """A simplified test function that always returns a fixed JSON message"""
    # Just return a fixed JSON string for testing
    return '{"n": "test", "c": "status", "d": "This is a test message", "t": 42}'
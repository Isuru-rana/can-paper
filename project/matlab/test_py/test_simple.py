# test_simple.py
try:
    import simple_receiver
    print("Successfully imported simple_receiver")
    
    # Test the function
    result = simple_receiver.get_test_message()
    print(f"Function result: {result}")
except Exception as e:
    print(f"Error: {e}")
import sys
import time

def typewriter_print(text, delay=0.03):
    """Prints text one character at a time for the RPG feel."""
    for char in str(text):
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()
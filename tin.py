import sys
import time
import os

# Check if running on Windows
if os.name == 'nt':
    import msvcrt
else:
    import select
    import tty
    import termios

def tin(maxruntime, prompt):
    ""
    Get input from user with a timeout.
    Returns the input immediately if Enter is pressed.
    Returns whatever is typed so far if maxruntime is reached.
    Supports both Windows (msvcrt) and Unix (termios).
    """
    sys.stdout.write(prompt)
    sys.stdout.flush()
    
    start_time = time.time()
    user_input = []
    
    if os.name == 'nt':
        # --- Windows Implementation ---
        while True:
            # Check timeout
            if time.time() - start_time > maxruntime:
                break
            
            # Check if key is pressed
            if msvcrt.kbhit():
                # Read char (returns bytes)
                char_bytes = msvcrt.getch()
                try:
                    char = char_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    continue # Skip non-decodable
                
                if char == '\r': # Enter key
                    sys.stdout.write('\n')
                    sys.stdout.flush()
                    return ''.join(user_input)
                
                elif char == '\x08': # Backspace
                    if user_input:
                        user_input.pop()
                        sys.stdout.write('\b \b')
                        sys.stdout.flush()
                
                elif ord(char) >= 32: # Printable
                    user_input.append(char)
                    sys.stdout.write(char)
                    sys.stdout.flush()
            else:
                # Small sleep to prevent high CPU usage
                time.sleep(0.01)
                
    else:
        # --- Unix/Linux/Mac Implementation ---
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        
        try:
            tty.setcbreak(fd)
            
            while True:
                remaining = maxruntime - (time.time() - start_time)
                if remaining <= 0:
                    break
                    
                rlist, _, _ = select.select([sys.stdin], [], [], remaining)
                
                if rlist:
                    char = sys.stdin.read(1)
                    
                    if char == '\n' or char == '\r':
                        sys.stdout.write('\n')
                        sys.stdout.flush()
                        return ''.join(user_input)
                    
                    elif char == '\x7f' or char == '\x08': # Backspace/Del
                        if user_input:
                            user_input.pop()
                            sys.stdout.write('\b \b')
                            sys.stdout.flush()
                    
                    elif ord(char) >= 32:
                        user_input.append(char)
                        sys.stdout.write(char)
                        sys.stdout.flush()
                else:
                    break
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    # Timeout reached
    sys.stdout.write('\n')
    sys.stdout.flush()
    return ''.join(user_input)
    print(f"You typed: '{result}'")

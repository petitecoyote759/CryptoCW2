import threading
import KeyHandler

latestSession = {} # used for console
sessionLock = threading.Lock()



def handleConsole():
    while True:
        command = input("> ")
        loweredCommand = command.lower()
        

        if loweredCommand in {"q", "quit"}:
            break

        elif loweredCommand in {"session", "sessions"}:
            print(f"Sessions:\n{latestSession}")

        elif loweredCommand in {"cycle"}:
            print(f"Beginning Cycle...")
            KeyHandler.cycleKeys()


        else:
            print(f"Command '{command}' not recognised.")

        
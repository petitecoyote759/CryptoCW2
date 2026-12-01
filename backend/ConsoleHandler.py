import threading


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


        else:
            print(f"Command '{command}' not recognised.")

        
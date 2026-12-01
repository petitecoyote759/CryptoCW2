import APIHandler
import getpass
import ResearcherHandler



# default creds of 'username' 'pass123'



















if __name__ == '__main__':
    print("Starting Program...")
    while True:
        print("Input role (researcher/leader/admin):")
        role: str = input()
        if role.lower() not in {"researcher", "leader", "admin"}:
            print("Invalid Role.\n\n\n")
            continue


        print("\nInput username:")
        username: str = input()
        print("\nInput password")
        password: str = getpass.getpass()
        response = APIHandler.loginResearcher(username, password)
        if response.ok:
            break
        else:
            print(f"Something went wrong: '{response, response.text}'\n\n\n")

    print("Successfully logged in.")

    if role == "researcher":
        ResearcherHandler.HandleInput()
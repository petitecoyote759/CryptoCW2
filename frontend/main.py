import APIHandler





if __name__ == '__main__':
    print("Starting Test")
    response = APIHandler.loginResearcher("username", "pass123")
    print(response, response.text)
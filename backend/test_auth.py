from getpass import getpass
from backend.services.auth import authenticate_user

username = input("Username: ")
password = getpass("Password: ")

user = authenticate_user(username, password)

if user:
    print("LOGIN SUCCESS")
    print(user)
else:
    print("LOGIN FAILED")

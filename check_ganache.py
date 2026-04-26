from web3 import Web3

def check_connection():
    url = "http://127.0.0.1:7545"
    print(f"Attempting to connect to Ganache at {url}...")
    
    try:
        w3 = Web3(Web3.HTTPProvider(url))
        if w3.is_connected():
            print("SUCCESS: Connected to Ganache!")
            print(f"Current Block Number: {w3.eth.block_number}")
            print(f"Number of Accounts: {len(w3.eth.accounts)}")
            return True
        else:
            print("FAILURE: Could not connect to Ganache.")
            print("Please check if Ganache is running and the port is set to 7545.")
            return False
    except Exception as e:
        print(f"ERROR: An exception occurred: {e}")
        return False

if __name__ == "__main__":
    check_connection()

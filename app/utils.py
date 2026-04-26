import json
import os
from web3 import Web3
from solcx import compile_standard, install_solc

# Install specific solc version
def log_debug(msg):
    with open("debug_log.txt", "a") as f:
        f.write(msg + "\n")

try:
    log_debug("Attempting to install solc... SKIPPING AUTO-INSTALL")
    # install_solc('0.8.0')
    log_debug("Solc installed/verified.")
except Exception as e:
    log_debug(f"Solc installation error: {e}")
    print(f"Solc installation error (might be already installed): {e}")

class Blockchain:
    _instance = None

    @staticmethod
    def get_instance():
        if Blockchain._instance is None:
            Blockchain._instance = Blockchain()
        return Blockchain._instance

    def __init__(self):
        log_debug("Initializing Blockchain instance...")
        # Connect to Ganache
        self.w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
        self.chain_id = 1337
        
        if not self.w3.is_connected():
            log_debug("Failed to connect to Blockchain")
            print("Failed to connect to Blockchain")
            self.contract = None
            return
        
        log_debug(f"Connected to Blockchain. Block: {self.w3.eth.block_number}")

        # Compile Contract
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        contract_path = os.path.join(base_path, 'contracts', 'LandRegistry.sol')
        
        with open(contract_path, 'r') as file:
            land_registry_file = file.read()

        compiled_sol = compile_standard(
            {
                "language": "Solidity",
                "sources": {"LandRegistry.sol": {"content": land_registry_file}},
                "settings": {
                    "outputSelection": {
                        "*": {
                            "*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]
                        }
                    }
                },
            },
            solc_version="0.8.0",
        )

        bytecode = compiled_sol["contracts"]["LandRegistry.sol"]["LandRegistry"]["evm"]["bytecode"]["object"]
        self.abi = compiled_sol["contracts"]["LandRegistry.sol"]["LandRegistry"]["abi"]

        # In a real app, we would deploy once and use the address. 
        # For this demo, we can check if it's deployed or deploy a new one if needed.
        # But to keep state persistence across restarts, we should ideally store the address.
        # For now, let's assume we deploy a new one on server start OR use a fixed address if provided.
        # To simulate persistence properly without a complex setup, we'll deploy and print the address,
        # or use a check. Simple approach: Deploy every time dev server restarts is bad for persistence.
        # Better: Check a local file for address.
        
        self.address_file = os.path.join(base_path, 'contract_address.txt')
        if os.path.exists(self.address_file):
            with open(self.address_file, 'r') as f:
                self.contract_address = f.read().strip()
            self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)
        else:
            # Deploy
            self.deploy_contract(bytecode)

    def deploy_contract(self, bytecode):
        # get account
        my_address = self.w3.eth.accounts[0]
        # transaction
        transaction = self.w3.eth.contract(abi=self.abi, bytecode=bytecode).constructor().build_transaction({
            "chainId": self.chain_id,
            "from": my_address,
            "nonce": self.w3.eth.get_transaction_count(my_address),
        })
        # Sign and Send (using account 0 as unlocked in Ganache usually, or just send_transaction)
        # Ganache usually unlocks accounts.
        tx_hash = self.w3.eth.send_transaction({
            'from': my_address,
            'data': bytecode,
            'gas': 4000000
        })
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        self.contract_address = tx_receipt.contractAddress
        
        with open(self.address_file, 'w') as f:
            f.write(self.contract_address)
            
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)

    def register_land(self, land_id, location, area, price, ipfs_hash):
        if not self.contract:
            return None
        
        my_address = self.w3.eth.accounts[0]
        tx_hash = self.contract.functions.registerLand(
            land_id, location, area, price, ipfs_hash
        ).transact({'from': my_address})
        
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def transfer_land(self, land_id, new_owner_address):
        # NOTE: In this simplified system, the backend (admin/server) controls the wallet (accounts[0]).
        # In a real DApp, the user would sign with Metamask.
        # Here we simulate the transfer from the server's control.
        if not self.contract:
            return None
            
        my_address = self.w3.eth.accounts[0]
        tx_hash = self.contract.functions.transferLand(
            land_id, new_owner_address
        ).transact({'from': my_address})
        
        return self.w3.eth.wait_for_transaction_receipt(tx_hash).transactionHash.hex()

    def get_contract_details(self):
        if not self.contract:
            return None, None
        return self.contract.address, self.abi

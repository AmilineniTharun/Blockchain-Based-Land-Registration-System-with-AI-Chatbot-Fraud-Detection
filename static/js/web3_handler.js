async function connectWallet() {
    if (window.ethereum) {
        try {
            await window.ethereum.request({ method: 'eth_requestAccounts' });

            // Switch to Ganache (Chain ID 1337)
            try {
                await window.ethereum.request({
                    method: 'wallet_switchEthereumChain',
                    params: [{ chainId: '0x539' }], // 1337 in hex
                });
            } catch (switchError) {
                // This error code indicates that the chain has not been added to MetaMask.
                if (switchError.code === 4902) {
                    try {
                        await window.ethereum.request({
                            method: 'wallet_addEthereumChain',
                            params: [
                                {
                                    chainId: '0x539',
                                    chainName: 'Ganache Local',
                                    rpcUrls: ['http://127.0.0.1:7545'],
                                    nativeCurrency: { name: 'ETH', symbol: 'ETH', decimals: 18 },
                                },
                            ],
                        });
                    } catch (addError) {
                        console.error('Failed to add network', addError);
                    }
                }
            }

            return new Web3(window.ethereum);
        } catch (error) {
            console.error(error);
            alert('Please allow MetaMask to connect.');
        }
    } else {
        console.warn("MetaMask not found");
        return null;
    }
    return null;
}

// Upload file to server -> IPFS
async function uploadToIPFS(file) {
    const formData = new FormData();
    formData.append('photo', file);

    // Get CSRF token
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    const response = await fetch('/upload-ipfs/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken
        },
        body: formData
    });

    if (response.ok) {
        const data = await response.json();
        return data.ipfs_hash;
    }
    throw new Error('IPFS Upload failed');
}

async function registerLandOnBlockchain(id, location, area, price, ipfsHash) {
    const web3 = await connectWallet();
    if (!web3) return null;

    try {
        const response = await fetch('/contract-config/');
        const config = await response.json();

        if (!config.address || !config.abi) {
            alert("Contract not deployed or configured on server.");
            return null;
        }

        const contract = new web3.eth.Contract(config.abi, config.address);
        const accounts = await web3.eth.getAccounts();
        const account = accounts[0];

        // Call contract with ipfsHash
        const receipt = await contract.methods.registerLand(id, location, area, price, ipfsHash)
            .send({ from: account });

        console.log("Transaction Receipt:", receipt);
        return receipt.transactionHash;
    } catch (error) {
        console.error(error);
        alert('Transaction failed: ' + error.message);
        return null;
    }
}

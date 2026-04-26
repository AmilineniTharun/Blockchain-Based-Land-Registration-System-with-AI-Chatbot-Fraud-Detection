# Land Registration System Using Blockchain

## Overview
A decentralized Land Registration System built with **Django** (Python) and **Ethereum Blockchain** (Solidity/Ganache). This project ensures secure, transparent, and immutable land records.

## 🚀 Key Features
- **Blockchain Security**: Land records are stored on the Ethereum blockchain.
- **MetaMask Integration**: Users sign transactions using their own crypto wallet.
- **IPFS Storage**: Land documents/images are decentralized (simulated or pinata).
- **Fraud Detection**: AI model (Isolation Forest) flags suspicious land prices.
- **Interactive Maps**: View property locations on OpenStreetMap.
- **QR Code Verification**: Scan QR codes to verify land authenticity instantly.
- **Dashboard**: Real-time statistics of registered lands.

## 🛠️ Prerequisites
1.  **Python** (3.8+)
2.  **Ganache** (For local blockchain) -> [Download Here](https://trufflesuite.com/ganache/)
3.  **MetaMask Extension** (Browser) -> [Download Here](https://metamask.io/)

## ⚡ Quick Start (Windows)
The easiest way to run the project:

1.  **Start Ganache**: Open the Ganache app and "Quickstart" a workspace (Port 7545).
2.  **Run the App**:
    *   Double-click **`run_project.bat`** in this folder.
    *   This will open the browser and start the server automatically.

---

## 📦 Manual Installation & Run
If you prefer running commands manually:

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Run Server**:
    ```bash
    python manage.py runserver --noreload
    ```
3.  **Access**: Open `http://127.0.0.1:8000`

## 📖 Usage Guide

### 1. Registering Land
- Go to **Add Land**.
- Upload a photo (stored on IPFS).
- Click **"Auto-Detect My Location"** for coordinates.
- Click **"Register on Blockchain & Save"**.
- **MetaMask**: A popup will ask you to confirm the transaction.
- **Offline Mode**: If you don't have MetaMask or Ganache, click "Save Details (Blockchain Offline)" to skip the blockchain step.

### 2. Verifying Land
- Go to **View Lands** or scan the **QR Code** of a property.
- The verification page shows the **Transaction Hash** and **Smart Contract Status**.

### 3. Dashboard
- Visit `/dashboard` to see charts of total value and verified lands.

## ⚠️ Troubleshooting
- **"Processing MetaMask Transaction..." stuck?** -> Check your browser extensions bar for a hidden MetaMask popup waiting for confirmation.
- **Blockchain Offline?** -> Ensure Ganache is running on port `7545`.

## 📂 Project Structure
- `app/`: Django views, models, and forms.
- `contracts/`: Solidity smart contracts.
- `static/js/web3_handler.js`: Frontend blockchain logic.
- `templates/`: HTML pages.

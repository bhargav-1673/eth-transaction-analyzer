import os
from dotenv import load_dotenv

load_dotenv(dotenv_path='../env/.env')

# Your Infura ID (may not be working)
INFURA_PROJECT_ID = os.getenv('INFURA_PROJECT_ID', 'deb071b91dcf4596b2358f9e2446603c')

# Infura URL for Ethereum mainnet
INFURA_URL = f"https://mainnet.infura.io/v3/{INFURA_PROJECT_ID}"

# Primary connection - use public RPCs that work
PRIMARY_RPC_URL = "https://bsc-dataseed.binance.org/"  # BSC works!
SECONDARY_RPC_URL = "https://api.avax.network/ext/bc/C/rpc"  # Avalanche works!

print(" Using BSC and Avalanche as primary chains")
print(" Email alerts removed - using webhook/SMS only")

# Analysis configuration
RISK_THRESHOLD = 70
HIGH_GAS_PRICE = 100

BURN_ADDRESSES = [
    '0x0000000000000000000000000000000000000000',
    '0x000000000000000000000000000000000000dead'
]

# Chain-specific settings
CHAIN_SETTINGS = {
    'ethereum': {
        'name': 'Ethereum',
        'native_token': 'ETH',
        'explorer': 'https://etherscan.io'
    },
    'bsc': {
        'name': 'Binance Smart Chain', 
        'native_token': 'BNB',
        'explorer': 'https://bscscan.com'
    },
    'avalanche': {
        'name': 'Avalanche',
        'native_token': 'AVAX', 
        'explorer': 'https://snowtrace.io'
    },
    'polygon': {
        'name': 'Polygon',
        'native_token': 'MATIC',
        'explorer': 'https://polygonscan.com'
    }
}

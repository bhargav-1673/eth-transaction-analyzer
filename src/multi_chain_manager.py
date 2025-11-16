import os
import sys
from web3 import Web3

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config.settings import INFURA_URL

class MultiChainManager:
    def __init__(self):
        """Initialize multi-blockchain support"""
        self.supported_chains = {
            'ethereum': {
                'name': 'Ethereum Mainnet',
                'chain_id': 1,
                'rpc_url': INFURA_URL,
                'explorer': 'https://etherscan.io',
                'native_token': 'ETH'
            },
            'polygon': {
                'name': 'Polygon Mainnet',
                'chain_id': 137,
                'rpc_url': f"https://polygon-mainnet.infura.io/v3/{os.getenv('INFURA_PROJECT_ID')}",
                'explorer': 'https://polygonscan.com',
                'native_token': 'MATIC'
            },
            'bsc': {
                'name': 'Binance Smart Chain',
                'chain_id': 56,
                'rpc_url': 'https://bsc-dataseed.binance.org/',
                'explorer': 'https://bscscan.com',
                'native_token': 'BNB'
            },
            'avalanche': {
                'name': 'Avalanche C-Chain',
                'chain_id': 43114,
                'rpc_url': 'https://api.avax.network/ext/bc/C/rpc',
                'explorer': 'https://snowtrace.io',
                'native_token': 'AVAX'
            },
            'arbitrum': {
                'name': 'Arbitrum One',
                'chain_id': 42161,
                'rpc_url': f"https://arbitrum-mainnet.infura.io/v3/{os.getenv('INFURA_PROJECT_ID')}",
                'explorer': 'https://arbiscan.io',
                'native_token': 'ETH'
            }
        }
        
        self.active_chains = {}
        self._initialize_chains()
        print(" Multi-chain manager initialized")

    def _initialize_chains(self):
        """Initialize connections to supported chains"""
        for chain_name, chain_config in self.supported_chains.items():
            try:
                w3 = Web3(Web3.HTTPProvider(chain_config['rpc_url']))
                if w3.is_connected():
                    self.active_chains[chain_name] = {
                        'w3': w3,
                        'config': chain_config,
                        'connected': True
                    }
                    print(f"    {chain_config['name']}: CONNECTED")
                else:
                    print(f"    {chain_config['name']}: FAILED")
            except Exception as e:
                print(f"    {chain_config['name']}: ERROR - {e}")

    def get_chain(self, chain_name):
        """
        Get Web3 instance for a specific chain
        
        Args:
            chain_name: Name of the chain ('ethereum', 'polygon', etc.)
            
        Returns:
            Web3 instance or None
        """
        chain = self.active_chains.get(chain_name)
        return chain['w3'] if chain and chain['connected'] else None

    def get_chain_info(self, chain_name):
        """Get information about a specific chain"""
        chain = self.active_chains.get(chain_name)
        if chain:
            w3 = chain['w3']
            return {
                'name': chain['config']['name'],
                'chain_id': chain['config']['chain_id'],
                'block_number': w3.eth.block_number,
                'gas_price': w3.eth.gas_price,
                'native_token': chain['config']['native_token'],
                'explorer': chain['config']['explorer'],
                'connected': True
            }
        return None

    def get_all_chain_status(self):
        """Get status of all supported chains"""
        status = {}
        for chain_name in self.supported_chains.keys():
            chain = self.active_chains.get(chain_name)
            if chain and chain['connected']:
                w3 = chain['w3']
                status[chain_name] = {
                    'name': chain['config']['name'],
                    'connected': True,
                    'block_number': w3.eth.block_number,
                    'latest_block': self._get_block_info(w3, w3.eth.block_number)
                }
            else:
                status[chain_name] = {
                    'name': self.supported_chains[chain_name]['name'],
                    'connected': False,
                    'block_number': None,
                    'latest_block': None
                }
        return status

    def _get_block_info(self, w3, block_number):
        """Get basic block information"""
        try:
            block = w3.eth.get_block(block_number)
            return {
                'block_number': block.number,
                'timestamp': block.timestamp,
                'transaction_count': len(block.transactions),
                'gas_used': block.gasUsed,
                'gas_limit': block.gasLimit
            }
        except Exception as e:
            return {'error': str(e)}

    def analyze_transaction_across_chains(self, tx_hash, chains=None):
        """
        Analyze a transaction across multiple chains (by hash)
        
        Args:
            tx_hash: Transaction hash to analyze
            chains: List of chain names to check (default: all active chains)
            
        Returns:
            dict: Analysis results from each chain
        """
        if chains is None:
            chains = list(self.active_chains.keys())
        
        results = {}
        
        for chain_name in chains:
            chain = self.active_chains.get(chain_name)
            if chain and chain['connected']:
                try:
                    w3 = chain['w3']
                    
                    # Get transaction receipt
                    tx_receipt = w3.eth.get_transaction_receipt(tx_hash)
                    
                    if tx_receipt:
                        # Get transaction details
                        tx = w3.eth.get_transaction(tx_hash)
                        
                        results[chain_name] = {
                            'found': True,
                            'chain': chain['config']['name'],
                            'block_number': tx_receipt.blockNumber,
                            'status': tx_receipt.status,  # 1 = success, 0 = failed
                            'gas_used': tx_receipt.gasUsed,
                            'from': tx['from'],
                            'to': tx['to'],
                            'value': tx['value'],
                            'gas_price': tx['gasPrice']
                        }
                    else:
                        results[chain_name] = {
                            'found': False,
                            'chain': chain['config']['name'],
                            'message': 'Transaction not found on this chain'
                        }
                        
                except Exception as e:
                    results[chain_name] = {
                        'found': False,
                        'chain': chain['config']['name'],
                        'error': str(e)
                    }
        
        return results

    def monitor_multiple_chains(self, callback_function):
        """
        Monitor multiple chains for new blocks
        
        Args:
            callback_function: Function to call when new block is found
                              Receives (chain_name, block_data)
        """
        import time
        import threading
        
        print(" Starting multi-chain monitoring...")
        
        def monitor_chain(chain_name):
            chain = self.active_chains.get(chain_name)
            if not chain or not chain['connected']:
                return
            
            w3 = chain['w3']
            last_block = w3.eth.block_number
            
            while True:
                try:
                    current_block = w3.eth.block_number
                    if current_block > last_block:
                        for block_num in range(last_block + 1, current_block + 1):
                            block_data = self._get_block_info(w3, block_num)
                            callback_function(chain_name, block_data)
                        last_block = current_block
                    
                    time.sleep(5)  # Check every 5 seconds
                    
                except Exception as e:
                    print(f" Error monitoring {chain_name}: {e}")
                    time.sleep(10)  # Wait longer on error
        
        # Start monitoring threads for each chain
        threads = []
        for chain_name in self.active_chains.keys():
            thread = threading.Thread(target=monitor_chain, args=(chain_name,), daemon=True)
            thread.start()
            threads.append(thread)
        
        return threads

# Test function
def test_multi_chain():
    """Test multi-chain functionality"""
    print(" Testing multi-chain manager...")
    
    manager = MultiChainManager()
    
    # Show chain status
    status = manager.get_all_chain_status()
    print("\\n Chain Status:")
    for chain, info in status.items():
        status_icon = "" if info['connected'] else ""
        print(f"   {status_icon} {info['name']}: {info['block_number'] or 'Not connected'}")
    
    # Test Ethereum specifically
    eth_info = manager.get_chain_info('ethereum')
    if eth_info:
        print(f"\\n Ethereum Info:")
        print(f"   Block: {eth_info['block_number']}")
        print(f"   Native Token: {eth_info['native_token']}")
        print(f"   Explorer: {eth_info['explorer']}")

if __name__ == "__main__":
    test_multi_chain()

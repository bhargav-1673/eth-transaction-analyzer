import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from web3 import Web3
    print(" Web3 imported successfully")
except ImportError as e:
    print(f" Failed to import Web3: {e}")
    sys.exit(1)

try:
    from config.settings import INFURA_URL, PRIMARY_RPC_URL
    print(" Config settings imported successfully")
except ImportError as e:
    print(f" Failed to import config: {e}")
    print(" Make sure you have:")
    print("   - config/__init__.py file")
    print("   - config/settings.py file")
    sys.exit(1)

class BlockchainConnector:
    def __init__(self):
        """Initialize connection to Ethereum blockchain"""
        print(" Initializing blockchain connection...")
        
        provider_url = INFURA_URL or PRIMARY_RPC_URL
        if not provider_url:
            print(" No provider URL configured. Please set INFURA_URL or PRIMARY_RPC_URL")
            self.connected = False
            return
            
        try:
            self.w3 = Web3(Web3.HTTPProvider(provider_url))
            self.connected = self.w3.is_connected()
            
            if self.connected:
                print(" Successfully connected to blockchain provider")
                print(f" Network ID: {self.w3.net.version}")
                print(f" Latest block: {self.w3.eth.block_number}")
            else:
                print(" Failed to connect to blockchain provider")
                print(" Check your RPC/Infura settings")
        except Exception as e:
            print(f" Error during blockchain connection: {e}")
            self.connected = False
    
    def get_latest_block(self):
        """Get the latest block number"""
        if self.connected:
            return self.w3.eth.block_number
        return None
    
    def get_block_info(self, block_number):
        """Get basic information about a block"""
        if self.connected:
            try:
                block = self.w3.eth.get_block(block_number)
                return {
                    'block_number': block.number,
                    'timestamp': block.timestamp,
                    'transaction_count': len(block.transactions),
                    'miner': block.miner
                }
            except Exception as e:
                print(f" Error getting block {block_number}: {e}")
                return None
        return None
    
    
    def get_transactions_by_block(self, block_number, max_transactions=50):
        """Get transactions from a specific block"""
        if not self.connected:
            print(" Not connected to blockchain")
            return []
        
        try:
            block = self.w3.eth.get_block(block_number, full_transactions=True)
            transactions = block.transactions[:max_transactions]  # Limit for testing
            
            print(f"?? Block {block_number}: {len(transactions)} transactions found")
            return transactions
        except Exception as e:
            print(f" Error getting transactions from block {block_number}: {e}")
            return []
    
    def get_recent_blocks(self, num_blocks=5):
        """Get recent blocks for analysis"""
        if not self.connected:
            return []
        
        latest_block = self.get_latest_block()
        blocks = []
        
        for i in range(num_blocks):
            block_number = latest_block - i
            block_info = self.get_block_info(block_number)
            if block_info:
                blocks.append(block_info)
        
        return blocks


    def test_connection(self):
        """Test the blockchain connection with basic operations"""
        if not self.connected:
            return {"connected": False, "error": "Not connected to blockchain"}
        
        try:
            latest_block = self.get_latest_block()
            block_info = self.get_block_info(latest_block)
            
            return {
                'connected': True,
                'latest_block': latest_block,
                'test_block_info': block_info
            }
        except Exception as e:
            return {"connected": False, "error": f"Connection test failed: {e}"}

def test_blockchain_connection():
    """Test function to verify blockchain connection"""
    print(" Testing blockchain connection...")
    connector = BlockchainConnector()
    result = connector.test_connection()
    
    if result.get('connected'):
        print(" Blockchain connection test: PASSED")
        if result.get('test_block_info'):
            print(f"   Latest block: {result['latest_block']}")
            print(f"   Transactions in block: {result['test_block_info']['transaction_count']}")
    else:
        print(" Blockchain connection test: FAILED")
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    return result

if __name__ == "__main__":
    test_blockchain_connection()


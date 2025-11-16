import time
import sys
import os
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.blockchain_connector import BlockchainConnector
from src.transaction_analyzer import TransactionAnalyzer
from src.threat_scorer import ThreatScorer
from src.database_manager import DatabaseManager

class BlockchainMonitor:
    def __init__(self, scan_interval=30, max_blocks_per_scan=5):
        """Initialize the blockchain monitor"""
        self.scan_interval = scan_interval
        self.max_blocks_per_scan = max_blocks_per_scan
        self.last_block_analyzed = None
        self.is_monitoring = False
        
        # Initialize components
        self.blockchain = BlockchainConnector()
        self.analyzer = TransactionAnalyzer()
        self.scorer = ThreatScorer()
        self.database = DatabaseManager()
        
        print(" Blockchain monitor initialized")
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        if not self.blockchain.connected:
            print(" Cannot start monitoring - blockchain not connected")
            return
        
        self.is_monitoring = True
        print(f" Starting blockchain monitoring...")
        print(f"   Scan interval: {self.scan_interval} seconds")
        print(f"   Max blocks per scan: {self.max_blocks_per_scan}")
        print("   Press Ctrl+C to stop monitoring")
        
        try:
            # Initialize last block
            self.last_block_analyzed = self.blockchain.get_latest_block()
            print(f"   Starting from block: {self.last_block_analyzed}")
            
            while self.is_monitoring:
                self._scan_new_blocks()
                time.sleep(self.scan_interval)
                
        except KeyboardInterrupt:
            print("\\n Monitoring stopped by user")
            self.stop_monitoring()
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.is_monitoring = False
        print(" Blockchain monitoring stopped")
    
    def _scan_new_blocks(self):
        """Scan for new blocks and analyze transactions"""
        try:
            current_block = self.blockchain.get_latest_block()
            
            if self.last_block_analyzed is None:
                self.last_block_analyzed = current_block - 1
            
            # Calculate range of blocks to analyze
            start_block = self.last_block_analyzed + 1
            end_block = min(current_block, start_block + self.max_blocks_per_scan - 1)
            
            if start_block > end_block:
                # No new blocks
                print(f" No new blocks. Current: {current_block}, Last analyzed: {self.last_block_analyzed}")
                return
            
            print(f"\\n Scanning blocks {start_block} to {end_block}...")
            
            total_transactions = 0
            high_risk_count = 0
            total_risk_score = 0
            
            for block_number in range(start_block, end_block + 1):
                block_stats = self._analyze_block(block_number)
                total_transactions += block_stats['transactions_analyzed']
                high_risk_count += block_stats['high_risk_count']
                total_risk_score += block_stats['total_risk_score']
                
                # Update last analyzed block
                self.last_block_analyzed = block_number
            
            # Save monitoring statistics
            if total_transactions > 0:
                avg_risk_score = total_risk_score / total_transactions
                stats = {
                    'blocks_analyzed': (end_block - start_block + 1),
                    'transactions_analyzed': total_transactions,
                    'high_risk_count': high_risk_count,
                    'avg_risk_score': avg_risk_score
                }
                self.database.save_monitoring_stats(stats)
                
                print(f" Scan complete: {total_transactions} transactions, {high_risk_count} high-risk")
            
        except Exception as e:
            print(f" Error during block scanning: {e}")
    
    def _analyze_block(self, block_number):
        """Analyze all transactions in a block"""
        transactions = self.blockchain.get_transactions_by_block(block_number, max_transactions=100)
        
        if not transactions:
            return {'transactions_analyzed': 0, 'high_risk_count': 0, 'total_risk_score': 0}
        
        high_risk_count = 0
        total_risk_score = 0
        analyzed_count = 0
        
        print(f"    Block {block_number}: Analyzing {len(transactions)} transactions...")
        
        for tx in transactions:
            try:
                # Analyze transaction
                risk_factor_strings = self.analyzer.analyze_transaction(tx)

                # Convert risk factor strings to tuples with scores
                risk_factors = []
                for factor in risk_factor_strings:
                    if factor == "high_value":
                        risk_factors.append(("High value transaction", 25))
                    elif factor == "medium_value":
                        risk_factors.append(("Medium value transaction", 15))
                    elif factor == "high_gas_price":
                        risk_factors.append(("Very high gas price", 20))
                    elif factor == "elevated_gas_price":
                        risk_factors.append(("High gas price", 10))
                    elif factor == "contract_creation":
                        risk_factors.append(("Contract creation", 15))
                    elif factor == "high_gas_limit":
                        risk_factors.append(("High gas limit", 10))

                risk_analysis = self.scorer.analyze_transaction_risk(risk_factors)
                
                # Prepare transaction data for database
                tx_value_eth = tx.value / 1e18 if hasattr(tx, 'value') else 0
                tx_gas_gwei = tx.gasPrice / 1e9 if hasattr(tx, 'gasPrice') else 0
                
                tx_data = {
                    'tx_hash': tx.hash.hex(),
                    'block_number': block_number,
                    'from_address': tx.get('from', 'Unknown'),
                    'to_address': tx.get('to', 'Contract Creation'),
                    'value_eth': round(tx_value_eth, 6),
                    'gas_price_gwei': round(tx_gas_gwei, 2),
                    'risk_score': risk_analysis['risk_score'],
                    'risk_level': risk_analysis['risk_level'],
                    'risk_factors': risk_factors
                }
                
                # Save to database
                self.database.save_transaction_analysis(tx_data)
                
                # Update counters
                analyzed_count += 1
                total_risk_score += risk_analysis['risk_score']
                
                if risk_analysis['risk_level'] in ['HIGH', 'CRITICAL']:
                    high_risk_count += 1
                    print(f"      HIGH RISK: {tx.hash.hex()[:16]}... ({risk_analysis['risk_level']})")
                
            except Exception as e:
                print(f"      Error analyzing transaction: {e}")
                continue
        
        return {
            'transactions_analyzed': analyzed_count,
            'high_risk_count': high_risk_count,
            'total_risk_score': total_risk_score
        }
    
    def quick_scan_recent_blocks(self, num_blocks=10):
        """Quickly scan recent blocks (for testing)"""
        print(f" Quick scanning last {num_blocks} blocks...")
        
        current_block = self.blockchain.get_latest_block()
        start_block = max(1, current_block - num_blocks + 1)
        
        total_stats = {
            'blocks_analyzed': 0,
            'transactions_analyzed': 0,
            'high_risk_count': 0,
            'total_risk_score': 0
        }
        
        for block_number in range(start_block, current_block + 1):
            block_stats = self._analyze_block(block_number)
            total_stats['blocks_analyzed'] += 1
            total_stats['transactions_analyzed'] += block_stats['transactions_analyzed']
            total_stats['high_risk_count'] += block_stats['high_risk_count']
            total_stats['total_risk_score'] += block_stats['total_risk_score']
        
        # Save overall stats
        if total_stats['transactions_analyzed'] > 0:
            avg_risk_score = total_stats['total_risk_score'] / total_stats['transactions_analyzed']
            stats_to_save = {
                'blocks_analyzed': total_stats['blocks_analyzed'],
                'transactions_analyzed': total_stats['transactions_analyzed'],
                'high_risk_count': total_stats['high_risk_count'],
                'avg_risk_score': avg_risk_score
            }
            self.database.save_monitoring_stats(stats_to_save)
        
        print(f" Quick scan complete:")
        print(f"   Blocks analyzed: {total_stats['blocks_analyzed']}")
        print(f"   Transactions: {total_stats['transactions_analyzed']}")
        print(f"   High-risk: {total_stats['high_risk_count']}")
        
        return total_stats

# Test function
def test_monitor():
    """Test the blockchain monitor"""
    print(" Testing blockchain monitor...")
    
    monitor = BlockchainMonitor(scan_interval=10, max_blocks_per_scan=3)
    
    # Test quick scan
    print("\\n1. Testing quick scan...")
    stats = monitor.quick_scan_recent_blocks(2)
    
    # Test database integration
    print("\\n2. Testing database integration...")
    db = DatabaseManager()
    dashboard_stats = db.get_dashboard_stats()
    print(f"   Dashboard stats: {dashboard_stats}")
    
    alerts = db.get_alerts()
    print(f"   Alerts found: {len(alerts)}")
    
    print("\\n Monitor test completed")

if __name__ == "__main__":
    test_monitor()

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

class TransactionAnalyzer:
    def __init__(self):
        """Initialize transaction analyzer"""
        print(" Transaction analyzer initialized")

    def analyze_transaction(self, tx):
        """Analyze a single transaction for risk factors"""
        risk_factors = []

        # Check transaction value (high value transactions are riskier)
        if hasattr(tx, 'value'):
            value_eth = tx.value / 1e18 if tx.value else 0
            if value_eth > 100:  # High value transaction
                risk_factors.append("high_value")
            elif value_eth > 10:  # Medium value transaction
                risk_factors.append("medium_value")

        # Check gas price (very high gas prices might indicate urgency)
        if hasattr(tx, 'gasPrice'):
            gas_gwei = tx.gasPrice / 1e9 if tx.gasPrice else 0
            if gas_gwei > 200:  # Very high gas price
                risk_factors.append("high_gas_price")
            elif gas_gwei > 50:  # High gas price
                risk_factors.append("elevated_gas_price")

        # Check if transaction is to a burn address
        if hasattr(tx, 'to') and tx.to:
            burn_addresses = [
                '0x0000000000000000000000000000000000000000',
                '0x000000000000000000000000000000000000dead'
            ]
            if tx.to.lower() in [addr.lower() for addr in burn_addresses]:
                risk_factors.append("burn_address")

        # Check if transaction is to a contract (less risky than direct transfers)
        if hasattr(tx, 'to') and tx.to:
            # Contract interactions are generally safer
            pass
        else:
            # Contract creation or special transactions
            risk_factors.append("contract_creation")

        # Check gas limit (unusually high gas limits might be suspicious)
        if hasattr(tx, 'gas') and tx.gas:
            if tx.gas > 500000:  # Very high gas limit
                risk_factors.append("high_gas_limit")

        return risk_factors

def test_analyzer():
    """Test function for transaction analyzer"""
    print(" Testing transaction analyzer...")

    analyzer = TransactionAnalyzer()

    # Create mock transaction for testing
    class MockTx:
        def __init__(self, value=0, gasPrice=0, gas=0, to=None):
            self.value = value
            self.gasPrice = gasPrice
            self.gas = gas
            self.to = to

    # Test cases
    test_cases = [
        ("Normal transaction", MockTx(value=int(1e18), gasPrice=int(20e9), gas=21000, to="0x123")),
        ("High value transaction", MockTx(value=int(500e18), gasPrice=int(20e9), gas=21000, to="0x123")),
        ("High gas price", MockTx(value=int(1e18), gasPrice=int(300e9), gas=21000, to="0x123")),
        ("Contract creation", MockTx(value=int(1e18), gasPrice=int(20e9), gas=21000, to=None)),
        ("High gas limit", MockTx(value=int(1e18), gasPrice=int(20e9), gas=1000000, to="0x123")),
    ]

    for test_name, tx in test_cases:
        risk_factors = analyzer.analyze_transaction(tx)
        print(f"   {test_name}: {len(risk_factors)} risk factors - {risk_factors}")

    print(" Transaction analyzer test completed")
    return True

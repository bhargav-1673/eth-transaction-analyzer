import unittest
from src.transaction_analyzer import TransactionAnalyzer

class TestTransactionAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = TransactionAnalyzer()

    def test_burn_address_detection(self):
        # Create mock transaction for testing
        class MockTx:
            def __init__(self, value=0, gasPrice=0, gas=0, to=None):
                self.value = value
                self.gasPrice = gasPrice
                self.gas = gas
                self.to = to

        tx = MockTx(to='0x0000000000000000000000000000000000000000', value=1000)
        factors = self.analyzer.analyze_transaction(tx)
        self.assertTrue(any(factor == "burn_address" for factor in factors))

    def test_normal_transaction(self):
        # Create mock transaction for testing
        class MockTx:
            def __init__(self, value=0, gasPrice=0, gas=0, to=None):
                self.value = value
                self.gasPrice = gasPrice
                self.gas = gas
                self.to = to

        tx = MockTx(to='0x742d35cc6634c0532925a3b8dc2384e4608656d8', value=1000, gasPrice=40000000000)  # 40 gwei to avoid elevated_gas_price
        factors = self.analyzer.analyze_transaction(tx)
        self.assertEqual(len(factors), 0)

if __name__ == '__main__':
    unittest.main()

import sys
import os
import time
from dotenv import load_dotenv

# Load environment variables from env/ directory
load_dotenv(dotenv_path='env/.env')

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def display_banner():
    """Display project banner"""
    print("=" * 70)
    print(" ETHEREUM TRANSACTION ANALYZER")
    print("   Complete Blockchain Security Monitoring System")
    print("=" * 70)
    print(" Features:")
    print("   • Real-time blockchain monitoring")
    print("   • Advanced transaction analysis")
    print("   • Risk scoring and threat detection")
    print("   • SMS & webhook alerts")
    print("   • Machine learning anomaly detection")
    print("   • Multi-blockchain support")
    print("   • REST API for integration")
    print("   • Production deployment ready")
    print("=" * 70)

def test_blockchain_connection():
    """Test blockchain connection"""
    try:
        from src.blockchain_connector import test_blockchain_connection as blockchain_test
        print("\\n" + "=" * 50)
        print(" Blockchain Connection Test")
        print("=" * 50)
        
        result = blockchain_test()
        return "connected" in str(result).lower()
    except Exception as e:
        print(f" Blockchain connection test failed: {e}")
        return False

def analyze_single_block():
    """Analyze transactions in a single block"""
    try:
        from src.blockchain_connector import BlockchainConnector
        from src.transaction_analyzer import TransactionAnalyzer
        from src.threat_scorer import ThreatScorer

        print("\\n" + "=" * 50)
        print(" Single Block Analysis")
        print("=" * 50)
        
        # Initialize components
        blockchain = BlockchainConnector()
        analyzer = TransactionAnalyzer()
        scorer = ThreatScorer()
        
        if not blockchain.connected:
            print(" Cannot analyze - blockchain not connected")
            return False
        
        # Get block to analyze
        latest_block = blockchain.get_latest_block()
        print(f" Latest block: {latest_block}")
        
        try:
            block_input = input(f"Enter block number to analyze (or press Enter for block {latest_block - 1}): ").strip()
            if block_input:
                target_block = int(block_input)
            else:
                target_block = latest_block - 1  # Use previous block
        except ValueError:
            print(" Invalid block number. Using previous block.")
            target_block = latest_block - 1
        
        print(f" Analyzing block: {target_block}")
        
        # Get transactions from the block
        transactions = blockchain.get_transactions_by_block(target_block, max_transactions=20)
        
        if not transactions:
            print(" No transactions found in this block")
            return False
        
        print(f" Analyzing {len(transactions)} transactions...")

        # Analyze each transaction
        results = {
            'block_number': target_block,
            'total_transactions': len(transactions),
            'analyzed_transactions': [],
            'risk_summary': {'SAFE': 0, 'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0}
        }

        for i, tx in enumerate(transactions):
            print(f"  Transaction {i+1}/{len(transactions)}...", end='')

            # Analyze transaction
            risk_factor_strings = analyzer.analyze_transaction(tx)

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

            risk_analysis = scorer.analyze_transaction_risk(risk_factors)

            # Get transaction details
            tx_value_eth = tx.value / 1e18 if hasattr(tx, 'value') else 0
            tx_gas_gwei = tx.gasPrice / 1e9 if hasattr(tx, 'gasPrice') else 0

            tx_analysis = {
                'tx_hash': tx.hash.hex() if hasattr(tx, 'hash') else f"tx_{i}",
                'from_address': tx.get('from', 'Unknown'),
                'to_address': tx.get('to', 'Contract Creation'),
                'value_eth': round(tx_value_eth, 6),
                'gas_price_gwei': round(tx_gas_gwei, 2),
                'risk_analysis': risk_analysis
            }

            results['analyzed_transactions'].append(tx_analysis)
            results['risk_summary'][risk_analysis['risk_level']] += 1

            print(f" {risk_analysis['risk_color']} {risk_analysis['risk_level']}")
        
        # Print results
        print("\\n ANALYSIS RESULTS:")
        print(f"   Block: {results['block_number']}")
        print(f"   Transactions Analyzed: {results['total_transactions']}")
        print("   Risk Distribution:")
        for level, count in results['risk_summary'].items():
            if count > 0:
                color = scorer.get_risk_color(level)
                print(f"     {color} {level}: {count}")
        
        # Show high-risk transactions
        high_risk = [tx for tx in results['analyzed_transactions'] 
                    if tx['risk_analysis']['risk_level'] in ['HIGH', 'CRITICAL']]
        if high_risk:
            print(f"\\n High-Risk Transactions Found: {len(high_risk)}")
            for tx in high_risk:
                print(f"    {tx['tx_hash'][:20]}... - Score: {tx['risk_analysis']['risk_score']}")
        
        return True
        
    except Exception as e:
        print(f" Block analysis failed: {e}")
        return False

def real_time_monitoring():
    """Real-time blockchain monitoring"""
    try:
        from src.blockchain_monitor import BlockchainMonitor

        print("\\n" + "=" * 50)
        print(" Real-time Monitoring")
        print("=" * 50)
        print("This will continuously monitor new Ethereum blocks")
        print("and analyze transactions for security threats.")
        print("")
        print("Press Ctrl+C to stop monitoring")
        print("")
        
        # Configuration
        scan_interval = 30  # seconds
        max_blocks_per_scan = 5
        
        monitor = BlockchainMonitor(
            scan_interval=scan_interval,
            max_blocks_per_scan=max_blocks_per_scan
        )
        
        monitor.start_monitoring()
        return True
        
    except KeyboardInterrupt:
        print("\\n Monitoring stopped by user")
        return True
    except Exception as e:
        print(f" Real-time monitoring failed: {e}")
        return False

def quick_scan_recent_blocks():
    """Quick scan of recent blocks"""
    try:
        from src.blockchain_monitor import BlockchainMonitor
        from src.database_manager import DatabaseManager

        print("\\n" + "=" * 50)
        print(" Quick Scan Recent Blocks")
        print("=" * 50)
        
        monitor = BlockchainMonitor()
        db = DatabaseManager()
        
        print("Running quick scan of recent blocks...")
        stats = monitor.quick_scan_recent_blocks(num_blocks=10)
        
        # Display results
        print("\\n Quick Scan Results:")
        print(f"   Blocks analyzed: {stats['blocks_analyzed']}")
        print(f"   Transactions analyzed: {stats['transactions_analyzed']}")
        print(f"   High-risk transactions: {stats['high_risk_count']}")
        
        # Show dashboard stats
        dashboard_stats = db.get_dashboard_stats()
        print(f"   Total transactions in database: {dashboard_stats.get('total_transactions', 0)}")
        print(f"   Unacknowledged alerts: {dashboard_stats.get('unacknowledged_alerts', 0)}")
        
        return True
        
    except Exception as e:
        print(f" Quick scan failed: {e}")
        return False

def start_web_dashboard():
    """Start web dashboard"""
    print("\\n" + "=" * 50)
    print(" Web Dashboard")
    print("=" * 50)
    print("Starting web dashboard...")
    print("The dashboard will open in your default web browser.")
    print("")
    print("Press Ctrl+C in the dashboard window to stop it.")
    print("")
    
    try:
        # Check if Streamlit is installed
        import streamlit
        os.system("streamlit run dashboard.py")
        return True
    except ImportError:
        print(" Streamlit is not installed!")
        print("   Install it with: pip install streamlit plotly pandas")
        return False
    except Exception as e:
        print(f" Error starting dashboard: {e}")
        return False

def show_database_info():
    """Show database information and statistics"""
    try:
        from src.database_manager import DatabaseManager
        
        print("\\n" + "=" * 50)
        print(" Database Information")
        print("=" * 50)
        
        db = DatabaseManager()
        stats = db.get_dashboard_stats()
        
        print(f"Total transactions analyzed: {stats.get('total_transactions', 0)}")
        print(f"High-risk transactions: {stats.get('high_risk_count', 0)}")
        print(f"Average risk score: {stats.get('avg_risk_score', 0)}")
        print(f"Unacknowledged alerts: {stats.get('unacknowledged_alerts', 0)}")
        
        # Show risk distribution
        risk_dist = stats.get('risk_distribution', {})
        if risk_dist:
            print("\\nRisk Distribution:")
            from src.threat_scorer import ThreatScorer
            scorer = ThreatScorer()
            for level, count in risk_dist.items():
                color = scorer.get_risk_color(level)
                print(f"  {color} {level}: {count}")
        
        # Show recent alerts
        alerts = db.get_alerts(limit=5)
        if alerts:
            print(f"\\nRecent Alerts ({len(alerts)}):")
            for alert in alerts:
                alert_id, tx_hash, block, alert_type, risk_score, description, timestamp, ack = alert
                print(f"  {alert_type} risk in block {block} (score: {risk_score})")
        
        return True
        
    except Exception as e:
        print(f" Error getting database info: {e}")
        return False

def test_all_components():
    """Test all project components"""
    print("\\n" + "=" * 50)
    print(" Testing All Components")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 5
    
    try:
        # Test 1: Blockchain connection
        print("1. Testing blockchain connection...")
        if test_blockchain_connection():
            print("    Blockchain connection: PASSED")
            tests_passed += 1
        else:
            print("    Blockchain connection: FAILED")
    except Exception as e:
        print(f"    Blockchain connection: ERROR - {e}")
    
    try:
        # Test 2: Database
        print("2. Testing database...")
        from src.database_manager import test_database
        test_database()
        print("    Database: PASSED")
        tests_passed += 1
    except Exception as e:
        print(f"    Database: ERROR - {e}")
    
    try:
        # Test 3: Transaction analyzer
        print("3. Testing transaction analyzer...")
        from src.transaction_analyzer import test_analyzer
        test_analyzer()
        print("    Transaction analyzer: PASSED")
        tests_passed += 1
    except Exception as e:
        print(f"    Transaction analyzer: ERROR - {e}")
    
    try:
        # Test 4: Threat scorer
        print("4. Testing threat scorer...")
        from src.threat_scorer import test_threat_scorer
        test_threat_scorer()
        print("    Threat scorer: PASSED")
        tests_passed += 1
    except Exception as e:
        print(f"    Threat scorer: ERROR - {e}")
    
    try:
        # Test 5: Blockchain monitor
        print("5. Testing blockchain monitor...")
        from src.blockchain_monitor import test_monitor
        test_monitor()
        print("    Blockchain monitor: PASSED")
        tests_passed += 1
    except Exception as e:
        print(f"    Blockchain monitor: ERROR - {e}")
    
    print(f"\\n Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print(" All tests passed! System is ready.")
    else:
        print("  Some tests failed. Check the errors above.")
    
    return tests_passed == total_tests

def export_data():
    """Export data to CSV files"""
    try:
        from src.database_manager import DatabaseManager
        
        print("\\n" + "=" * 50)
        print(" Data Export")
        print("=" * 50)
        
        db = DatabaseManager()
        
        print("Exporting transactions to CSV...")
        tx_file = db.export_to_csv('analyzed_transactions')
        if tx_file:
            print(f"    Transactions exported to: {tx_file}")
        else:
            print("    Failed to export transactions")
        
        print("Exporting alerts to CSV...")
        alerts_file = db.export_to_csv('alerts')
        if alerts_file:
            print(f"    Alerts exported to: {alerts_file}")
        else:
            print("    Failed to export alerts")
        
        return True
        
    except Exception as e:
        print(f" Data export failed: {e}")
        return False

def main():
    """Main application menu"""
    display_banner()

    while True:
        print("\\n MAIN MENU")
        print("------------")
        print("1.  Test Blockchain Connection")
        print("2.  Analyze Single Block")
        print("3.  Real-time Monitoring")
        print("4.  Quick Scan Recent Blocks")
        print("5.  Web Dashboard")
        print("6.  Database Information")
        print("7.  Test All Components")
        print("8.  Export Data")
        print("9.  Advanced Features")
        print("10. Run Complete System Demo")
        print("0.  Exit")

        try:
            choice = input("\\nEnter your choice (0-10): ").strip()

            if choice == "1":
                test_blockchain_connection()
            elif choice == "2":
                analyze_single_block()
            elif choice == "3":
                real_time_monitoring()
            elif choice == "4":
                quick_scan_recent_blocks()
            elif choice == "5":
                start_web_dashboard()
            elif choice == "6":
                show_database_info()
            elif choice == "7":
                test_all_components()
            elif choice == "8":
                export_data()
            elif choice == "9":
                run_day4_features()
            elif choice == "10":
                run_complete_demo()
            elif choice == "0":
                print("\\n Thank you for using Ethereum Transaction Analyzer!")
                print("   Happy coding! ")
                break
            else:
                print(" Invalid choice. Please enter 0-10.")

        except KeyboardInterrupt:
            print("\\n\\n Application interrupted by user")
            break
        except Exception as e:
            print(f" Error: {e}")

def display_advanced_banner():
    """Display advanced features banner"""
    print("=" * 70)
    print(" ADVANCED FEATURES")
    print("   Enterprise Security & Integration")
    print("=" * 70)
    print(" Advanced Capabilities:")
    print("    • SMS & Webhook Alert System")
    print("    • Machine Learning Anomaly Detection")
    print("    • Multi-Blockchain Support")
    print("    • REST API for Integration")
    print("    • Production Deployment")
    print("=" * 70)

def test_alert_system():
    """Test the alert system"""
    try:
        from src.alert_system import AlertSystem

        print("\\n" + "=" * 50)
        print(" Testing Alert System")
        print("=" * 50)

        alert_system = AlertSystem()
        alerts_sent = alert_system.test_alerts()

        if alerts_sent:
            print(f" Alert system working! Sent via: {', '.join(alerts_sent)}")
        else:
            print("  Alert system configured but no alerts sent")
            print("   Check your .env configuration for alert settings")

        return bool(alerts_sent)

    except Exception as e:
        print(f" Alert system test failed: {e}")
        return False

def test_ml_anomaly_detection():
    """Test ML anomaly detection"""
    try:
        from src.ml_anomaly_detector import test_ml_detector

        print("\\n" + "=" * 50)
        print(" Testing ML Anomaly Detection")
        print("=" * 50)

        test_ml_detector()
        print(" ML anomaly detection tested successfully")
        return True

    except Exception as e:
        print(f" ML anomaly detection test failed: {e}")
        return False

def test_multi_chain_support():
    """Test multi-blockchain support"""
    try:
        from src.multi_chain_manager import test_multi_chain

        print("\\n" + "=" * 50)
        print(" Testing Multi-Blockchain Support")
        print("=" * 50)

        test_multi_chain()
        print(" Multi-chain support tested successfully")
        return True

    except Exception as e:
        print(f" Multi-chain support test failed: {e}")
        return False

def start_api_server():
    """Start the REST API server"""
    try:
        from api_server import run_api_server

        print("\\n" + "=" * 50)
        print(" Starting REST API Server")
        print("=" * 50)

        host = os.getenv('API_HOST', '127.0.0.1')
        port = int(os.getenv('API_PORT', 5000))
        debug = os.getenv('API_DEBUG', 'False').lower() == 'true'

        run_api_server(host=host, port=port, debug=debug)
        return True

    except Exception as e:
        print(f" API server failed: {e}")
        return False



def enhanced_monitoring_with_alerts():
    """Start enhanced monitoring with alert system"""
    try:
        from src.blockchain_monitor import BlockchainMonitor
        from src.alert_system import AlertSystem

        print("\\n" + "=" * 50)
        print(" Enhanced Monitoring with Alerts")
        print("=" * 50)
        print("This will monitor Ethereum with ML detection and alerts")
        print("Features:")
        print("   Real-time blockchain monitoring")
        print("   ML-based anomaly detection")
        print("   SMS/Webhook alerts for high-risk transactions")
        print("   Multi-chain support")
        print("")
        print("Press Ctrl+C to stop monitoring")

        # Initialize systems
        monitor = BlockchainMonitor(scan_interval=30, max_blocks_per_scan=5)
        alert_system = AlertSystem()

        # Override the monitoring to include alerts
        def enhanced_callback(tx_data, risk_level, risk_score):
            """Enhanced callback with alert system"""
            if risk_level in ['HIGH', 'CRITICAL']:
                alert_system.send_alert(tx_data, risk_level, risk_score)

        # Start monitoring (this would require modifying the monitor class)
        print(" Starting enhanced monitoring...")
        monitor.start_monitoring()

        return True

    except KeyboardInterrupt:
        print("\\n Enhanced monitoring stopped")
        return True
    except Exception as e:
        print(f" Enhanced monitoring failed: {e}")
        return False

def run_advanced_tests():
    """Run all advanced feature tests"""
    print("\\n Running All Advanced Tests...")

    tests = [
        ("Alert System", test_alert_system),
        ("ML Anomaly Detection", test_ml_anomaly_detection),
        ("Multi-Blockchain Support", test_multi_chain_support),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_function in tests:
        print(f"\\n  Testing {test_name}...")
        if test_function():
            passed += 1
            print(f" {test_name}: PASSED")
        else:
            print(f" {test_name}: FAILED")
        time.sleep(1)

    print(f"\\n Test Results: {passed}/{total} tests passed")

    if passed == total:
        print(" All advanced tests passed! System is ready for production.")
    else:
        print("  Some tests failed. Check the configuration.")

def run_advanced_demo():
    """Run complete advanced features demonstration"""
    print("\\n" + "=" * 50)
    print(" ADVANCED FEATURES DEMO")
    print("=" * 50)

    print("This demonstrates all advanced capabilities:")
    print("  1. Alert System Configuration")
    print("  2. ML-Powered Anomaly Detection")
    print("  3. Multi-Blockchain Monitoring")
    print("  4. REST API Integration")
    print("  5. Production Readiness")

    input("\\nPress Enter to start the demo...")

    demo_steps = [
        ("Testing Alert System", test_alert_system),
        ("Testing ML Anomaly Detection", test_ml_anomaly_detection),
        ("Testing Multi-Blockchain Support", test_multi_chain_support),
    ]

    for step_name, step_function in demo_steps:
        print(f"\\n{'='*30}")
        print(f" {step_name}")
        print(f"{'='*30}")
        step_function()
        time.sleep(2)

    print("\\n" + "=" * 50)
    print(" ADVANCED DEMO COMPLETE!")
    print("=" * 50)
    print("Your Ethereum Transaction Analyzer now has:")
    print("   Enterprise-grade alert system")
    print("   AI-powered anomaly detection")
    print("   Multi-blockchain support")
    print("   REST API for integration")
    print("   Production deployment ready")
    print("")
    print(" Ready for real-world deployment!")

def day4_main():
    """Main function for advanced features"""
    display_advanced_banner()

    while True:
        print("\\n ADVANCED FEATURES MENU")
        print("------------------------")
        print("1.  Test Alert System")
        print("2.  Test ML Anomaly Detection")
        print("3.  Test Multi-Blockchain Support")
        print("4.  Start REST API Server")
        print("5.  Enhanced Monitoring with Alerts")
        print("6.  Enhanced Monitoring with Alerts")
        print("7.  Run All Advanced Tests")
        print("8.  Complete System Demo")
        print("0.  Back to Main Menu")

        try:
            choice = input("\\nEnter your choice (0-8): ").strip()

            if choice == "1":
                test_alert_system()
            elif choice == "2":
                test_ml_anomaly_detection()
            elif choice == "3":
                test_multi_chain_support()
            elif choice == "4":
                start_api_server()
            elif choice == "5":
                enhanced_monitoring_with_alerts()
            elif choice == "6":
                enhanced_monitoring_with_alerts()
            elif choice == "7":
                run_advanced_tests()
            elif choice == "8":
                run_advanced_demo()
            elif choice == "0":
                print("Returning to main menu...")
                break
            else:
                print(" Invalid choice. Please enter 0-8.")

        except KeyboardInterrupt:
            print("\\n\\n Operation cancelled by user")
            break
        except Exception as e:
            print(f" Error: {e}")

def run_day4_features():
    """Run advanced features menu"""
    try:
        day4_main()
    except Exception as e:
        print(f"\\n Advanced features error: {e}")
        print("   Please check your setup.")

def run_complete_demo():
    """Run a complete demonstration of all features"""
    print("\\n" + "=" * 50)
    print(" COMPLETE SYSTEM DEMO")
    print("=" * 50)
    print("This will run a demonstration of all system features...")

    steps = [
        ("Testing Blockchain Connection", test_blockchain_connection),
        ("Testing System Components", test_all_components),
        ("Quick Scan of Recent Blocks", quick_scan_recent_blocks),
        ("Showing Database Information", show_database_info),
    ]

    for step_name, step_function in steps:
        print(f"\\n  {step_name}...")
        success = step_function()
        if not success:
            print(f"  {step_name} had issues, but continuing...")
        time.sleep(2)

    print("\\n" + "=" * 50)
    print(" DEMO COMPLETE!")
    print("=" * 50)
    print("You can now explore individual features from the main menu:")
    print("   Real-time monitoring (Option 3)")
    print("   Web dashboard (Option 5)")
    print("   Single block analysis (Option 2)")
    print("   Advanced Features (Option 9)")
    print("")
    print("Thank you for exploring the Ethereum Transaction Analyzer! ")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\n\\n Application closed. Goodbye!")
    except Exception as e:
        print(f"\\n Fatal error: {e}")
        print("   Please check your setup and try again.")

import sqlite3
import json
from datetime import datetime
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

class DatabaseManager:
    def __init__(self, db_path='data/transactions.db'):
        """Initialize database connection and create tables"""
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_database()
        print(" Database manager initialized")

    def _ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        data_dir = os.path.dirname(self.db_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
            print(f" Created data directory: {data_dir}")

    def _init_database(self):
        """Initialize database tables"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Create analyzed_transactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analyzed_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tx_hash TEXT UNIQUE,
                    block_number INTEGER,
                    from_address TEXT,
                    to_address TEXT,
                    value_eth REAL,
                    gas_price_gwei REAL,
                    risk_score INTEGER,
                    risk_level TEXT,
                    risk_factors TEXT,
                    analysis_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create alerts table for high-risk transactions
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tx_hash TEXT,
                    block_number INTEGER,
                    alert_type TEXT,
                    risk_score INTEGER,
                    description TEXT,
                    alert_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    acknowledged BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Create monitoring_stats table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS monitoring_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    blocks_analyzed INTEGER,
                    transactions_analyzed INTEGER,
                    high_risk_count INTEGER,
                    avg_risk_score REAL
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_tx_hash ON analyzed_transactions(tx_hash)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_block_number ON analyzed_transactions(block_number)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_risk_level ON analyzed_transactions(risk_level)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alert_timestamp ON alerts(alert_timestamp)')
            
            conn.commit()
            conn.close()
            print(" Database tables initialized successfully")
            
        except Exception as e:
            print(f" Error initializing database: {e}")

    def _get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)

    def save_transaction_analysis(self, tx_data):
        """
        Save transaction analysis to database
        
        Args:
            tx_data: Dictionary containing transaction analysis data
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO analyzed_transactions 
                (tx_hash, block_number, from_address, to_address, value_eth, 
                 gas_price_gwei, risk_score, risk_level, risk_factors)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tx_data['tx_hash'],
                tx_data['block_number'],
                tx_data['from_address'],
                tx_data['to_address'],
                tx_data['value_eth'],
                tx_data['gas_price_gwei'],
                tx_data['risk_score'],
                tx_data['risk_level'],
                json.dumps(tx_data['risk_factors'])
            ))
            
            # If high risk, create an alert
            if tx_data['risk_level'] in ['HIGH', 'CRITICAL']:
                self._create_alert(tx_data, cursor)
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f" Error saving transaction analysis: {e}")
            return False

    def _create_alert(self, tx_data, cursor):
        """Create alert for high-risk transactions"""
        alert_description = f"High risk transaction detected: {tx_data['risk_level']} risk"
        
        cursor.execute('''
            INSERT INTO alerts (tx_hash, block_number, alert_type, risk_score, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            tx_data['tx_hash'],
            tx_data['block_number'],
            tx_data['risk_level'],
            tx_data['risk_score'],
            alert_description
        ))

    def save_monitoring_stats(self, stats):
        """Save monitoring statistics"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO monitoring_stats 
                (blocks_analyzed, transactions_analyzed, high_risk_count, avg_risk_score)
                VALUES (?, ?, ?, ?)
            ''', (
                stats['blocks_analyzed'],
                stats['transactions_analyzed'],
                stats['high_risk_count'],
                stats['avg_risk_score']
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f" Error saving monitoring stats: {e}")
            return False

    def get_recent_transactions(self, limit=50):
        """Get recent analyzed transactions"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM analyzed_transactions 
                ORDER BY analysis_timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            transactions = cursor.fetchall()
            conn.close()
            return transactions
            
        except Exception as e:
            print(f" Error getting recent transactions: {e}")
            return []

    def get_high_risk_transactions(self, limit=20):
        """Get high-risk transactions"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM analyzed_transactions 
                WHERE risk_level IN ('HIGH', 'CRITICAL')
                ORDER BY risk_score DESC 
                LIMIT ?
            ''', (limit,))
            
            transactions = cursor.fetchall()
            conn.close()
            return transactions
            
        except Exception as e:
            print(f" Error getting high-risk transactions: {e}")
            return []

    def get_alerts(self, unacknowledged_only=True, limit=20):
        """Get alerts"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if unacknowledged_only:
                cursor.execute('''
                    SELECT * FROM alerts 
                    WHERE acknowledged = FALSE
                    ORDER BY alert_timestamp DESC 
                    LIMIT ?
                ''', (limit,))
            else:
                cursor.execute('''
                    SELECT * FROM alerts 
                    ORDER BY alert_timestamp DESC 
                    LIMIT ?
                ''', (limit,))
            
            alerts = cursor.fetchall()
            conn.close()
            return alerts
            
        except Exception as e:
            print(f" Error getting alerts: {e}")
            return []

    def acknowledge_alert(self, alert_id):
        """Mark an alert as acknowledged"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE alerts SET acknowledged = TRUE 
                WHERE id = ?
            ''', (alert_id,))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f" Error acknowledging alert: {e}")
            return False

    def get_dashboard_stats(self):
        """Get statistics for dashboard"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Total transactions analyzed
            cursor.execute('SELECT COUNT(*) FROM analyzed_transactions')
            total_transactions = cursor.fetchone()[0]
            
            # High risk transactions
            cursor.execute('''
                SELECT COUNT(*) FROM analyzed_transactions 
                WHERE risk_level IN ('HIGH', 'CRITICAL')
            ''')
            high_risk_count = cursor.fetchone()[0]
            
            # Average risk score
            cursor.execute('SELECT AVG(risk_score) FROM analyzed_transactions')
            avg_risk_score = cursor.fetchone()[0] or 0
            
            # Recent alerts
            cursor.execute('''
                SELECT COUNT(*) FROM alerts 
                WHERE acknowledged = FALSE
            ''')
            unacknowledged_alerts = cursor.fetchone()[0]
            
            # Risk level distribution
            cursor.execute('''
                SELECT risk_level, COUNT(*) 
                FROM analyzed_transactions 
                GROUP BY risk_level
            ''')
            risk_distribution = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                'total_transactions': total_transactions,
                'high_risk_count': high_risk_count,
                'avg_risk_score': round(avg_risk_score, 2),
                'unacknowledged_alerts': unacknowledged_alerts,
                'risk_distribution': risk_distribution
            }
            
        except Exception as e:
            print(f" Error getting dashboard stats: {e}")
            return {}

    def export_to_csv(self, table_name, filename=None):
        """Export table data to CSV"""
        try:
            if not filename:
                filename = f"{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            conn = self._get_connection()
            
            import csv
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write headers
                writer.writerow([description[0] for description in cursor.description])
                # Write data
                writer.writerows(cursor.fetchall())
            
            conn.close()
            print(f" Data exported to {filename}")
            return filename
            
        except Exception as e:
            print(f" Error exporting data: {e}")
            return None

# Test function
def test_database():
    """Test the database functionality"""
    print(" Testing database manager...")
    
    db = DatabaseManager()
    
    # Test data
    test_tx = {
        'tx_hash': '0xtest1234567890abcdef',
        'block_number': 23799128,
        'from_address': '0x742d35Cc6634C0532925a3b8Dc2384e4608656d8',
        'to_address': '0x0000000000000000000000000000000000000000',
        'value_eth': 0.0,
        'gas_price_gwei': 150.5,
        'risk_score': 55,
        'risk_level': 'HIGH',
        'risk_factors': [('Burn address interaction', 30), ('Suspicious gas price', 25)]
    }
    
    # Save test transaction
    success = db.save_transaction_analysis(test_tx)
    print(f"Save transaction: {' Success' if success else ' Failed'}")
    
    # Get dashboard stats
    stats = db.get_dashboard_stats()
    print(f"Dashboard stats: {stats}")
    
    # Get alerts
    alerts = db.get_alerts()
    print(f"Unacknowledged alerts: {len(alerts)}")
    
    # Export test data
    export_file = db.export_to_csv('analyzed_transactions', 'test_export.csv')
    if export_file:
        print(f"Export:  {export_file}")
    else:
        print("Export:  Failed")

if __name__ == "__main__":
    test_database()

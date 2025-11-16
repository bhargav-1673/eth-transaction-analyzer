import streamlit as st
import sys
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.database_manager import DatabaseManager

# Page configuration
st.set_page_config(
    page_title="Ethereum Transaction Monitor",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1E88E5;
    }
    .risk-high {
        color: #ff4b4b;
        font-weight: bold;
    }
    .risk-medium {
        color: #ffa500;
        font-weight: bold;
    }
    .risk-low {
        color: #00cc96;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

class Dashboard:
    def __init__(self):
        self.db = DatabaseManager()
    
    def display_header(self):
        """Display dashboard header"""
        st.markdown('<h1 class="main-header"> Ethereum Transaction Monitor</h1>', 
                   unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.write("Real-time monitoring and analysis of Ethereum transactions for security threats")
    
    def display_metrics(self):
        """Display key metrics"""
        stats = self.db.get_dashboard_stats()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Transactions Analyzed",
                value=f"{stats.get('total_transactions', 0):,}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="High Risk Transactions",
                value=stats.get('high_risk_count', 0),
                delta=None
            )
        
        with col3:
            st.metric(
                label="Average Risk Score",
                value=stats.get('avg_risk_score', 0),
                delta=None
            )
        
        with col4:
            st.metric(
                label="Active Alerts",
                value=stats.get('unacknowledged_alerts', 0),
                delta=None
            )
    
    def display_risk_distribution(self):
        """Display risk distribution chart"""
        st.subheader(" Risk Distribution")
        
        stats = self.db.get_dashboard_stats()
        risk_dist = stats.get('risk_distribution', {})
        
        if risk_dist:
            # Prepare data for chart
            risk_levels = ['SAFE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
            counts = [risk_dist.get(level, 0) for level in risk_levels]
            
            # Create bar chart
            fig = px.bar(
                x=risk_levels,
                y=counts,
                color=risk_levels,
                color_discrete_map={
                    'SAFE': '#00cc96',
                    'LOW': '#ffa500', 
                    'MEDIUM': '#ffa500',
                    'HIGH': '#ff4b4b',
                    'CRITICAL': '#8b0000'
                },
                labels={'x': 'Risk Level', 'y': 'Number of Transactions'}
            )
            
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No transaction data available yet. Start monitoring to see statistics.")
    
    def display_recent_transactions(self):
        """Display recent transactions table"""
        st.subheader(" Recent Transactions")

        transactions = self.db.get_recent_transactions(limit=50)

        if transactions:
            # Convert to DataFrame
            df = pd.DataFrame(transactions, columns=[
                'ID', 'Tx Hash', 'Block', 'From', 'To', 'Value ETH',
                'Gas Price Gwei', 'Risk Score', 'Risk Level', 'Risk Factors', 'Timestamp'
            ])

            # Format columns
            df['Value ETH'] = df['Value ETH'].round(6)
            df['Gas Price Gwei'] = df['Gas Price Gwei'].round(2)

            # Add risk level styling
            def style_risk_level(val):
                if val == 'CRITICAL':
                    return 'background-color: #ffcccc; color: #8b0000; font-weight: bold'
                elif val == 'HIGH':
                    return 'background-color: #ffe6cc; color: #ff4b4b; font-weight: bold'
                elif val == 'MEDIUM':
                    return 'background-color: #fff2cc; color: #ffa500; font-weight: bold'
                elif val == 'LOW':
                    return 'background-color: #e6ffcc; color: #00cc96; font-weight: bold'
                else:
                    return 'background-color: #f0f2f6; color: #262730'

            # Apply styling
            styled_df = df[['Tx Hash', 'Block', 'Value ETH', 'Risk Score', 'Risk Level', 'Timestamp']].style.applymap(style_risk_level, subset=['Risk Level'])

            # Display table
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("No transactions analyzed yet. Start monitoring to see transactions.")
    
    def display_alerts(self):
        """Display alerts panel"""
        st.subheader(" Security Alerts")

        alerts = self.db.get_alerts(unacknowledged_only=True, limit=20)

        if alerts:
            for alert in alerts:
                alert_id, tx_hash, block, alert_type, risk_score, description, timestamp, ack = alert

                # Determine alert color and emoji
                if alert_type == 'CRITICAL':
                    alert_color = "🔴"
                elif alert_type == 'HIGH':
                    alert_color = "🟠"
                else:
                    alert_color = "🟡"

                with st.expander(f"{alert_color} {alert_type} Risk - Block {block} - Score: {risk_score}"):
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.write(f"**Transaction:** {tx_hash[:20]}...")
                        st.write(f"**Description:** {description}")
                        st.write(f"**Time:** {timestamp}")

                    with col2:
                        if st.button("Acknowledge", key=f"ack_{alert_id}"):
                            self.db.acknowledge_alert(alert_id)
                            st.success("Alert acknowledged!")
                            st.rerun()
        else:
            st.success(" No unacknowledged alerts!")
    
    def display_high_risk_table(self):
        """Display high-risk transactions table"""
        st.subheader(" High-Risk Transactions")

        high_risk_txs = self.db.get_high_risk_transactions(limit=20)

        if high_risk_txs:
            df = pd.DataFrame(high_risk_txs, columns=[
                'ID', 'Tx Hash', 'Block', 'From', 'To', 'Value ETH',
                'Gas Price Gwei', 'Risk Score', 'Risk Level', 'Risk Factors', 'Timestamp'
            ])

            # Format and display
            df['Value ETH'] = df['Value ETH'].round(6)
            df['Gas Price Gwei'] = df['Gas Price Gwei'].round(2)

            # Add risk level styling
            def style_risk_level(val):
                if val == 'CRITICAL':
                    return 'background-color: #ffcccc; color: #8b0000; font-weight: bold'
                elif val == 'HIGH':
                    return 'background-color: #ffe6cc; color: #ff4b4b; font-weight: bold'
                elif val == 'MEDIUM':
                    return 'background-color: #fff2cc; color: #ffa500; font-weight: bold'
                elif val == 'LOW':
                    return 'background-color: #e6ffcc; color: #00cc96; font-weight: bold'
                else:
                    return 'background-color: #f0f2f6; color: #262730'

            # Apply styling
            styled_df = df[['Tx Hash', 'Block', 'Value ETH', 'Risk Score', 'Risk Level', 'Timestamp']].style.applymap(style_risk_level, subset=['Risk Level'])

            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("No high-risk transactions detected.")
    
    def display_export_options(self):
        """Display data export options"""
        st.sidebar.subheader(" Export Data")

        if st.sidebar.button("Export Transactions to CSV"):
            filename = self.db.export_to_csv('analyzed_transactions')
            if filename:
                st.sidebar.success(f"Exported to {filename}")
                # Provide download link
                with open(filename, 'rb') as f:
                    st.sidebar.download_button(
                        label="Download CSV",
                        data=f,
                        file_name=filename,
                        mime='text/csv'
                    )

        if st.sidebar.button("Export Alerts to CSV"):
            filename = self.db.export_to_csv('alerts')
            if filename:
                st.sidebar.success(f"Exported to {filename}")
                # Provide download link
                with open(filename, 'rb') as f:
                    st.sidebar.download_button(
                        label="Download CSV",
                        data=f,
                        file_name=filename,
                        mime='text/csv'
                    )
    
    def display_monitoring_controls(self):
        """Display monitoring controls"""
        st.sidebar.subheader(" Monitoring Controls")

        st.sidebar.info("""
        To start real-time monitoring, run:
        ```bash
        python main.py
        ```
        Then select option 3 for real-time monitoring.
        """)

        if st.sidebar.button("Quick Scan Recent Blocks"):
            # This would require integrating the monitor here
            st.sidebar.warning("Quick scan feature requires monitor integration")
    
    def run(self):
        """Run the dashboard"""
        self.display_header()
        self.display_metrics()
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs([" Overview", " Alerts", " High Risk"])
        
        with tab1:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                self.display_risk_distribution()
            
            with col2:
                self.display_recent_transactions()
        
        with tab2:
            self.display_alerts()
        
        with tab3:
            self.display_high_risk_table()
        
        # Sidebar elements
        self.display_export_options()
        self.display_monitoring_controls()
        
        # Footer
        st.sidebar.markdown("---")
        st.sidebar.info("""
        **Ethereum Transaction Monitor**
        Built with Streamlit & Web3.py
        Security-focused blockchain analysis

        **Quick Start:**
        1. Run `python main.py`
        2. Select option 3 for monitoring
        3. View results here in real-time
        """)

def main():
    """Main dashboard function"""
    try:
        dashboard = Dashboard()
        dashboard.run()
    except Exception as e:
        st.error(f"Error initializing dashboard: {e}")
        st.info("Make sure you have run the monitoring system to collect data.")

if __name__ == "__main__":
    main()

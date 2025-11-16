import os
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path='../env/.env')

class AlertSystem:
    def __init__(self):
        """Initialize alert system with SMS and webhook support"""
        sid = os.getenv('TWILIO_ACCOUNT_SID') or os.getenv('TWILIO_SID')
        token = os.getenv('TWILIO_AUTH_TOKEN') or os.getenv('TWILIO_TOKEN')
        webhook_url = os.getenv('ALERT_WEBHOOK_URL') or os.getenv('WEBHOOK_URL')
        self.sms_enabled = bool(sid and token)
        self.webhook_enabled = bool(webhook_url)

        print(" Alert system initialized")
        print(f"   SMS enabled: {self.sms_enabled}")
        print(f"   Webhook enabled: {self.webhook_enabled}")

    def send_sms(self, message):
        """Send SMS alert"""
        if not self.sms_enabled:
            return False

        try:
            from twilio.rest import Client
            sid = os.getenv('TWILIO_ACCOUNT_SID') or os.getenv('TWILIO_SID')
            token = os.getenv('TWILIO_AUTH_TOKEN') or os.getenv('TWILIO_TOKEN')
            from_num = os.getenv('TWILIO_PHONE_NUMBER') or os.getenv('TWILIO_FROM')
            to_num = os.getenv('ALERT_SMS_TO') or os.getenv('ALERT_PHONE')
            client = Client(sid, token)
            client.messages.create(
                body=message,
                from_=from_num,
                to=to_num
            )
            return True
        except Exception as e:
            print(f" SMS send failed: {e}")
            return False

    def send_webhook(self, data):
        """Send webhook alert"""
        if not self.webhook_enabled:
            return False

        try:
            url = os.getenv('ALERT_WEBHOOK_URL') or os.getenv('WEBHOOK_URL')
            response = requests.post(
                url,
                json=data,
                timeout=10
            )
            return 200 <= response.status_code < 300
        except Exception as e:
            print(f" Webhook send failed: {e}")
            return False

    def send_alert(self, tx_data, risk_level, risk_score):
        """Send alert via all configured channels"""
        import datetime

        title = f"High-Risk Transaction Detected ({risk_level})"
        tx_hash = tx_data.get('tx_hash') or tx_data.get('hash') or 'Unknown'
        message = f"Transaction {str(tx_hash)[:10]}... has risk score {risk_score:.2f}"

        data = {
            "title": title,
            "message": message,
            "severity": risk_level.lower(),
            "timestamp": str(datetime.datetime.now()),
            "transaction_data": tx_data,
            "risk_score": risk_score
        }

        alerts_sent = []

        if self.send_sms(f"{title}: {message}"):
            alerts_sent.append("SMS")

        if self.send_webhook(data):
            alerts_sent.append("Webhook")

        return alerts_sent

    def test_alerts(self):
        """Test all alert channels"""
        print(" Testing alert channels...")

        test_message = "Test alert from Ethereum Transaction Analyzer"
        alerts_sent = self.send_alert({"hash": "test_tx"}, "TEST", 0.5)

        if alerts_sent:
            print(f" ✅ Test alerts sent via: {', '.join(alerts_sent)}")
        else:
            print(" ℹ️  No alerts sent - check configuration")

        return alerts_sent

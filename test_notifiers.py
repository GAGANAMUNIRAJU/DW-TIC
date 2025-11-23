from app.alerts.alerts_namespace import broadcast_alert

# Simulate an alert detection
test_alert = {
    "severity": "HIGH",
    "message": "Email leak detected for domain example.com",
    "source": "DarkLeakMirror1"
}

broadcast_alert(test_alert)

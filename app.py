from flask import Flask, render_template, request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import random

app = Flask(__name__)

# Simulated GPIO for demonstration (would use RPi.GPIO on Raspberry Pi)
class SimulatedGPIO:
    def __init__(self):
        self.BUZZER_PIN = 18
        self.MOTION_SENSOR_PIN = 23
        self.buzzer_state = False
        self.motion_detected = False
        
    def output(self, pin, state):
        if pin == self.BUZZER_PIN:
            self.buzzer_state = state
            print(f"Buzzer turned {'ON' if state else 'OFF'}")
            
    def input(self, pin):
        if pin == self.MOTION_SENSOR_PIN:
            return self.motion_detected
        return False

# Initialize simulated GPIO
gpio = SimulatedGPIO()

# Email configuration (update with your details)
EMAIL_ADDRESS = "your_email@gmail.com"
EMAIL_PASSWORD = "your_app_password"
TO_EMAIL = "user@example.com"

# System status
system_status = "on"

# Toggle buzzer
def toggle_buzzer(state):
    gpio.output(gpio.BUZZER_PIN, state)

# Send email alert
def send_email_alert(location, emergency=False):
    if emergency:
        subject = f"ALERT: Emergency Activated at Your Home"
        body = f"Emergency button has been activated at your home. Please check immediately. Time: {time.strftime('%Y-%m-%d %H:%M:%S')}."
    else:
        subject = f"AlertSphere: Motion Detected in {location}"
        body = f"Motion has been detected in {location} at {time.strftime('%Y-%m-%d %H:%M:%S')}."
    
    print(f"Would send email: {subject}")
    
    # In a real implementation, you would send the email here
    # For now, we'll just simulate it
    '''
    msg = MIMEMultipart()
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = TO_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_ADDRESS, TO_EMAIL, text)
        server.quit()
        print("Email alert sent successfully")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
    '''
    
    return True

# Motion detection simulation
def simulate_motion_detection():
    while True:
        if system_status == "on":
            # Randomly simulate motion
            if random.random() > 0.8:
                gpio.motion_detected = True
                print("Motion detected!")
                
                # Trigger buzzer
                toggle_buzzer(True)
                
                # Send email alert
                send_email_alert("Living Room")
                
                # Wait for 5 seconds
                time.sleep(5)
                
                # Turn off buzzer
                toggle_buzzer(False)
                gpio.motion_detected = False
            else:
                time.sleep(2)
        else:
            time.sleep(1)

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/toggle-system', methods=['POST'])
def toggle_system():
    global system_status
    
    data = request.get_json()
    action = data.get('action')
    
    if action == 'toggle':
        # Toggle system status
        system_status = "off" if system_status == "on" else "on"
        
        # If turning off, make sure buzzer is off
        if system_status == "off":
            toggle_buzzer(False)
        
        print(f"System toggled to: {system_status}")
        return jsonify({'status': 'success', 'message': 'System toggled', 'system_status': system_status})
    
    return jsonify({'status': 'error', 'message': 'Invalid action'})

@app.route('/trigger-emergency', methods=['POST'])
def trigger_emergency():
    data = request.get_json()
    
    if data.get('emergency'):
        # Trigger buzzer
        toggle_buzzer(True)
        
        # Send emergency email
        send_email_alert("EMERGENCY situation", emergency=True)
        
        print("Emergency triggered")
        return jsonify({'status': 'success', 'message': 'Emergency triggered'})
    
    return jsonify({'status': 'error', 'message': 'Invalid request'})

if __name__ == '__main__':
    # Start motion detection simulation in a separate thread
    motion_thread = threading.Thread(target=simulate_motion_detection)
    motion_thread.daemon = True
    motion_thread.start()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
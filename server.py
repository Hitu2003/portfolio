# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, send_from_directory
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__, static_folder='.')

# -------------------------------------------------------
# STEP 1: Go to https://myaccount.google.com/security
# STEP 2: Turn ON 2-Step Verification
# STEP 3: Search "App passwords" -> Generate -> copy it
# STEP 4: Paste the 16-char password below (no spaces)
# -------------------------------------------------------
GMAIL_USER     = "jadavhitakshi@gmail.com"
GMAIL_APP_PASS = "agealjwcszbbhikh"

@app.route('/')
def index():
    return send_from_directory('.', 'port.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/send-email', methods=['POST'])
def send_email():
    data = request.get_json()
    name    = data.get('name', '').strip()
    email   = data.get('email', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    if not all([name, email, subject, message]):
        return jsonify({'success': False, 'error': 'All fields are required.'}), 400

    if GMAIL_APP_PASS == "YOUR_16_CHAR_APP_PASSWORD":
        return jsonify({'success': False, 'error': 'Gmail App Password not set in server.py'}), 500

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Portfolio Contact: " + subject
        msg['From']    = GMAIL_USER
        msg['To']      = GMAIL_USER
        msg['Reply-To'] = email

        body = (
            "New message from your portfolio:\n\n"
            "Name:    " + name + "\n"
            "Email:   " + email + "\n"
            "Subject: " + subject + "\n\n"
            "Message:\n" + message
        )
        html_body = (
            "<html><body style='font-family:sans-serif;color:#333;'>"
            "<h2 style='color:#059669;'>New Portfolio Message</h2>"
            "<p><b>Name:</b> " + name + "</p>"
            "<p><b>From:</b> <a href='mailto:" + email + "'>" + email + "</a></p>"
            "<p><b>Subject:</b> " + subject + "</p>"
            "<hr/><p style='white-space:pre-wrap;'>" + message + "</p>"
            "</body></html>"
        )

        msg.attach(MIMEText(body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))

        # Python 2.7 compatible — no 'with' statement
        smtp = smtplib.SMTP('smtp.gmail.com', 587)
        smtp.ehlo()
        smtp.starttls()
        smtp.ehlo()
        smtp.login(GMAIL_USER, GMAIL_APP_PASS)
        smtp.sendmail(GMAIL_USER, GMAIL_USER, msg.as_string())
        smtp.quit()

        print("Email sent successfully to " + GMAIL_USER)
        return jsonify({'success': True})

    except Exception as e:
        print("Email error: " + str(e))
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 50)
    print("Portfolio Server - http://localhost:8000")
    print("=" * 50)
    app.run(port=8000, debug=False)

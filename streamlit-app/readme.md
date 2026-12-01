# Python Web Application Deployment on Amazon Linux 2023

This document describes the complete deployment process for a Python web application hosted on GitHub and deployed to Amazon EC2 using:

- Amazon Linux 2023
- Python Virtual Environment
- Streamlit
- Systemd Service
- Nginx Reverse Proxy
- Optional SSL using Let's Encrypt

---

# Architecture

```text
Internet
    |
    v
Nginx (80/443)
    |
    v
Streamlit (8501)
    |
    v
Python Application
```

---

# Prerequisites

- AWS Account
- EC2 Instance (Amazon Linux 2023)
- GitHub Repository
- SSH Key Pair
- Security Group allowing:

| Port | Protocol | Purpose |
|--------|----------|-----------|
| 22 | TCP | SSH |
| 80 | TCP | HTTP |
| 443 | TCP | HTTPS |

---

# Step 1: Connect to EC2

```bash
ssh -i mykey.pem ec2-user@SERVER-IP
```

Update Operating System:

```bash
sudo dnf update -y
```

---

# Step 2: Install Git

```bash
sudo dnf install git -y
```

Verify:

```bash
git --version
```

---

# Step 3: Install Python

Verify Python:

```bash
python3 --version
```

Install if needed:

```bash
sudo dnf install python3 python3-pip -y
```

---

# Step 4: Clone Repository

SSH Method:

```bash
git clone git@github.com:rathodhe-a/python-web-app.git
```

Or HTTPS:

```bash
git clone https://github.com/rathodhe-a/python-web-app.git
```

Navigate into project:

```bash
cd python-web-app/streamlit-app
```

---

# Step 5: Create Virtual Environment

```bash
python3 -m venv venv
```

Activate:

```bash
source venv/bin/activate
```

---

# Step 6: Install Application Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Verify:

```bash
pip list
```

---

# Step 7: Test Application

For Streamlit:

```bash
streamlit run app.py --server.port 8501
```

Browse:

```text
http://SERVER-IP:8501
```

Stop application:

```bash
CTRL+C
```

---

# Step 8: Create Systemd Service

Create service:

```bash
sudo vi /etc/systemd/system/streamlit.service
```

Paste:

```ini
[Unit]
Description=Streamlit Application
After=network.target

[Service]
User=ec2-user
Group=ec2-user

WorkingDirectory=/home/ec2-user/python-web-app/streamlit-app

Environment="PATH=/home/ec2-user/python-web-app/streamlit-app/venv/bin"

ExecStart=/home/ec2-user/python-web-app/streamlit-app/venv/bin/streamlit run streamlit-app/app.py \
--server.port 8501 \
--server.address 0.0.0.0

Restart=always

[Install]
WantedBy=multi-user.target
```

Reload:

```bash
sudo systemctl daemon-reload
```

Enable:

```bash
sudo systemctl enable streamlit
```

Start:

```bash
sudo systemctl start streamlit
```

Check status:

```bash
sudo systemctl status streamlit
```

View logs:

```bash
sudo journalctl -u streamlit -f
```

---

# Step 9: Install Nginx

Install:

```bash
sudo dnf install nginx -y
```

Enable:

```bash
sudo systemctl enable nginx
```

Start:

```bash
sudo systemctl start nginx
```

Verify:

```bash
systemctl status nginx
```

---

# Step 10: Configure Reverse Proxy

Create configuration:

```bash
sudo vi /etc/nginx/conf.d/streamlit.conf
```

Paste:

```nginx
server {

    listen 80;
    server_name _;

    location / {

        proxy_pass http://127.0.0.1:8501;

        proxy_http_version 1.1;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

    }

}
```

Validate:

```bash
sudo nginx -t
```

Reload:

```bash
sudo systemctl reload nginx
```

Access:

```text
http://SERVER-IP
```

---

# Step 11: Configure Domain (Optional)

Example:

```text
app.example.com
```

Create Route53 record:

```text
A Record
→ EC2 Public IP
```

or

```text
Alias Record
→ Load Balancer
```

---

# Step 12: Enable HTTPS SSL

Install Certbot:

```bash
sudo dnf install python3-certbot-nginx -y
```

Generate certificate:

```bash
sudo certbot --nginx -d app.example.com
```

Certificates stored at:

```bash
/etc/letsencrypt/live/
```

Verify renewal:

```bash
sudo systemctl status certbot-renew.timer
```

---

# Future Application Updates

SSH to server:

```bash
ssh ec2-user@SERVER-IP
```

Navigate to application:

```bash
cd ~/python-web-app
```

Pull latest changes:

```bash
git pull origin main
```

Activate environment:

```bash
source venv/bin/activate
```

Install updated dependencies:

```bash
pip install -r requirements.txt
```

Restart application:

```bash
sudo systemctl restart streamlit
```

Check status:

```bash
sudo systemctl status streamlit
```

---

# Useful Commands

Check running service:

```bash
sudo systemctl status streamlit
```

Restart application:

```bash
sudo systemctl restart streamlit
```

Stop application:

```bash
sudo systemctl stop streamlit
```

View application logs:

```bash
sudo journalctl -u streamlit -f
```

Restart Nginx:

```bash
sudo systemctl restart nginx
```

Check Nginx configuration:

```bash
sudo nginx -t
```

---

# Recommended Project Structure

```text
python-web-app/streamlit-app
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── venv/
│
└── logs/
```

---

# Deployment Workflow Summary

```bash
git clone repository
cd repository
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
create streamlit.service
install nginx
configure reverse proxy
start service
browse application
```

Application URL:

```text
http://SERVER-IP
```

SSL URL:

```text
https://app.example.com
```

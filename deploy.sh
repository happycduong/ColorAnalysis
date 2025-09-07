# Production deployment script
#!/bin/bash

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3 python3-pip python3-venv nginx

# Create application directory
sudo mkdir -p /var/www/christinesayscheese
sudo chown $USER:$USER /var/www/christinesayscheese

# Copy application files
cp -r * /var/www/christinesayscheese/

# Create virtual environment
cd /var/www/christinesayscheese
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create systemd service
sudo tee /etc/systemd/system/christinesayscheese.service > /dev/null <<EOF
[Unit]
Description=Christine Says Cheese Color Analysis App
After=network.target

[Service]
User=$USER
WorkingDirectory=/var/www/christinesayscheese
Environment="PATH=/var/www/christinesayscheese/venv/bin"
ExecStart=/var/www/christinesayscheese/venv/bin/gunicorn --config gunicorn.conf.py app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Start and enable service
sudo systemctl daemon-reload
sudo systemctl start christinesayscheese
sudo systemctl enable christinesayscheese

# Configure Nginx
sudo tee /etc/nginx/sites-available/christinesayscheese > /dev/null <<EOF
server {
    listen 80;
    server_name christinesayscheese.com www.christinesayscheese.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /static {
        alias /var/www/christinesayscheese/static;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/christinesayscheese /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

echo "Deployment complete! Your app should be available at http://christinesayscheese.com"


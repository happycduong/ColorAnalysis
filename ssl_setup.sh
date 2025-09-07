# SSL Configuration for Nginx
# Run this after initial deployment to add HTTPS

# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d christinesayscheese.com -d www.christinesayscheese.com

# Auto-renewal
sudo crontab -e
# Add this line: 0 12 * * * /usr/bin/certbot renew --quiet


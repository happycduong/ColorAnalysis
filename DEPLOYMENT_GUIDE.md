# Deployment Guide for christinesayscheese.com

## Option 1: DigitalOcean (Recommended - Easiest)

### Step 1: Create DigitalOcean Account
1. Go to [digitalocean.com](https://digitalocean.com)
2. Sign up for an account
3. Add a payment method

### Step 2: Create a Droplet
1. Click "Create" → "Droplets"
2. Choose "Ubuntu 22.04 LTS"
3. Choose "Basic" plan
4. Select "Regular Intel" with 1GB RAM ($6/month)
5. Choose a datacenter close to your users
6. Add your SSH key or create a password
7. Click "Create Droplet"

### Step 3: Get Your Server IP
- Your droplet will have a public IP like: `164.92.123.456`
- This is your server's IP address

### Step 4: Deploy Your App
1. SSH into your server: `ssh root@YOUR_SERVER_IP`
2. Upload your code using the deployment script:
   ```bash
   # On your local machine
   scp -r ./* root@YOUR_SERVER_IP:/root/app/
   ```
3. Run the deployment script:
   ```bash
   # On the server
   cd /root/app/
   chmod +x deploy.sh
   ./deploy.sh
   ```

### Step 5: Configure Domain
1. Go to your domain registrar (where you bought christinesayscheese.com)
2. Add an A record:
   - **Name**: `@` (or leave blank)
   - **Value**: `YOUR_SERVER_IP`
   - **TTL**: `3600`
3. Add another A record:
   - **Name**: `www`
   - **Value**: `YOUR_SERVER_IP`
   - **TTL**: `3600`

## Option 2: Railway.app (Free Tier)

### Step 1: Prepare Your Code
1. Create a `Procfile` in your project root:
   ```
   web: gunicorn app:app
   ```

2. Create a `runtime.txt` file:
   ```
   python-3.11.0
   ```

### Step 2: Deploy to Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will automatically deploy your app
6. You'll get a URL like: `https://your-app-name.railway.app`

### Step 3: Configure Custom Domain
1. In Railway dashboard, go to "Settings" → "Domains"
2. Add your custom domain: `christinesayscheese.com`
3. Update your DNS records as instructed by Railway

## Option 3: Render.com (Free Tier)

### Step 1: Prepare Your Code
Same as Railway - create `Procfile` and `runtime.txt`

### Step 2: Deploy to Render
1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your repository
5. Configure:
   - **Name**: `christinesayscheese`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
6. Click "Create Web Service"

### Step 3: Configure Custom Domain
1. In your service settings, go to "Custom Domains"
2. Add `christinesayscheese.com`
3. Update DNS records as instructed

## DNS Configuration

Once you have your server IP or hosting URL, configure your domain:

### For DigitalOcean (IP Address):
```
Type: A
Name: @
Value: YOUR_SERVER_IP
TTL: 3600

Type: A  
Name: www
Value: YOUR_SERVER_IP
TTL: 3600
```

### For Railway/Render (CNAME):
```
Type: CNAME
Name: @
Value: your-app-name.railway.app
TTL: 3600

Type: CNAME
Name: www
Value: your-app-name.railway.app
TTL: 3600
```

## SSL Certificate Setup

After deployment, set up HTTPS:

### For DigitalOcean:
```bash
# SSH into your server
ssh root@YOUR_SERVER_IP

# Run SSL setup
cd /root/app/
chmod +x ssl_setup.sh
./ssl_setup.sh
```

### For Railway/Render:
SSL is automatically provided.

## Testing Your Deployment

1. Wait 5-10 minutes for DNS propagation
2. Visit `http://christinesayscheese.com`
3. Test the color analysis feature
4. Set up SSL for HTTPS

## Cost Comparison

| Service | Monthly Cost | Setup Difficulty | Features |
|---------|-------------|------------------|----------|
| DigitalOcean | $6-12 | Medium | Full control, custom domain |
| Railway | Free | Easy | Auto-deploy, SSL included |
| Render | Free | Easy | Auto-deploy, SSL included |
| AWS | $10-20 | Hard | Most features, complex setup |

## Recommended Approach

**For beginners**: Start with Railway.app (free, easy setup)
**For production**: Use DigitalOcean (reliable, full control)

Your app will be accessible at:
- **IP Address**: `http://YOUR_SERVER_IP:5000` (temporary)
- **Domain**: `https://christinesayscheese.com` (after DNS setup)


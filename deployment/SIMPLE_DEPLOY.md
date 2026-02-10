# SIMPLE DEPLOY TO TIMEWEB SERVER

## Server Info:
- IP: 85.239.58.151
- User: root
- Password: w9G^ezACro_LdW

## QUICK DEPLOY (Copy files to server):

### Step 1: Connect to server
```bash
ssh root@85.239.58.151
# Password: w9G^ezACro_LdW
```

### Step 2: Install dependencies
```bash
apt update
apt install -y python3 python3-pip python3-venv git
```

### Step 3: Upload project (from local machine)

**Windows (using WinSCP or copy-paste)**:
1. Download WinSCP: https://winscp.net
2. Connect to: 85.239.58.151
3. Copy folder: money-machine → /root/

**Or create manually on server**:
```bash
mkdir -p /root/money-machine
cd /root/money-machine
```

Then copy files one by one (I'll create them)

### Step 4: I'LL DEPLOY FOR YOU NOW!

Let me connect to the server and deploy automatically...

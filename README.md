# Local SOCKS5 Proxy via Cisco AnyConnect in Docker

A Dockerized solution that creates a local SOCKS5 proxy server through a Cisco AnyConnect VPN connection. This allows you to route your application traffic through a Cisco VPN tunnel without affecting your entire system.

> **Note:** A similar tool for OpenVPN is also available at [open-vpn-socks-proxy](https://github.com/ixabolfazl/open-vpn-socks-proxy)

## Features

- 🔒 Secure Cisco AnyConnect VPN connection inside Docker container
- 🌐 Local SOCKS5 proxy server (default port: 4080)
- 🔄 Automatic reconnection on connection loss
- 🐳 Easy deployment with Docker Compose


## How It Works

This project uses Docker to create an isolated network environment where:

1. **OpenConnect Client** establishes a VPN tunnel to your Cisco AnyConnect server
2. **Dante SOCKS5 Server** runs inside the container and routes traffic through the VPN tunnel
3. **Your Applications** connect to the local SOCKS5 proxy to access the internet through the VPN

```
Your App → SOCKS5 Proxy (localhost:4080) → Cisco VPN Tunnel → Internet
```

## Prerequisites

- Docker and Docker Compose installed
- Cisco AnyConnect VPN server address
- VPN credentials (username and password)

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ixabolfazl/cisco-socks-proxy.git
cd cisco-socks-proxy
```

### 2. Configure Environment Variables

Copy the example environment file and edit it with your credentials:

```bash
cp .env.example .env
```

Edit `.env` file:

```env
SOCKS_PORT=4080
VPN_SERVER=your-server.example.com
VPN_USERNAME=your-username
VPN_PASSWORD=your-password
MAX_RETRIES=999
RETRY_DELAY=5
```

### 3. Build and Start the Container

```bash
docker-compose up -d
```

### 4. Check Connection Status

```bash
docker logs cisco-proxy --tail=50 -f
```

You should see logs indicating successful VPN connection and SOCKS5 proxy initialization.

## Usage

Once the container is running, you can configure your applications to use the SOCKS5 proxy at `localhost:4080`.

### Using with Chrome/Chromium Browsers

Install the [Proxy SwitchyOmega](https://chromewebstore.google.com/detail/proxy-switchyomega-3-zero/pfnededegaaopdmhkdmcofjmoldfiped?hl=en) extension:

1. Install the extension from Chrome Web Store
2. Open SwitchyOmega options
3. Create a new profile (SOCKS5)
4. Configure:
   - Protocol: `SOCKS5`
   - Server: `127.0.0.1` (or `localhost`)
   - Port: `4080`
5. Save and activate the profile

### Using with Telegram

Telegram has built-in SOCKS5 proxy support:

1. Open Telegram Settings
2. Go to **Data and Storage** → **Proxy Settings**
3. Add a SOCKS5 proxy:
   - Server: `127.0.0.1`
   - Port: `4080`
   - Leave username and password empty
4. Enable the proxy

### System-Wide Proxy (Linux/macOS/Windows)

For system-wide tunneling, you can use [Throne](https://github.com/throneproj/Throne), a powerful proxy management tool that supports SOCKS5 proxies.

### Command-Line Tools

#### cURL

```bash
curl --socks5 127.0.0.1:4080 https://ifconfig.me
```

#### wget

```bash
wget -e use_proxy=yes -e socks_proxy=127.0.0.1:4080 https://ifconfig.me
```

#### Git

```bash
git config --global http.proxy socks5://127.0.0.1:4080
git config --global https.proxy socks5://127.0.0.1:4080
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SOCKS_PORT` | Local port for SOCKS5 proxy | `4080` |
| `VPN_SERVER` | Cisco AnyConnect server address | - |
| `VPN_USERNAME` | VPN username | - |
| `VPN_PASSWORD` | VPN password | - |
| `MAX_RETRIES` | Maximum reconnection attempts | `999` |
| `RETRY_DELAY` | Delay between reconnection attempts (seconds) | `5` |

### Custom SOCKS Port

To use a different port, modify the `SOCKS_PORT` in your `.env` file:

```env
SOCKS_PORT=8080
```


## Support the Project  

If you find this project useful, giving a **star (⭐)** is more than enough. Thank you!  

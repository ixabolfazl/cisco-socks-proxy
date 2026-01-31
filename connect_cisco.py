#!/usr/bin/env python3
"""
Cisco AnyConnect VPN CLI Client
Simple CLI script to connect to Cisco VPN using openconnect
"""

import subprocess
import sys
import os
import time


class CiscoVPNClient:
    def __init__(self, server, username, password):
        self.server = server
        self.username = username
        self.password = password
        self.process = None

    def log(self, message, prefix="INFO"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{prefix}] {message}", flush=True)

    def connect(self):
        try:
            self.log(f"Starting connection to {self.server}", "INFO")
            self.log(f"Username: {self.username}", "INFO")

            cmd = [
                "openconnect",
                self.server,
                "--user",
                self.username,
            ]

            self.log(f"Executing: {' '.join(cmd)}", "DEBUG")

            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
            )

            output_buffer = ""
            connected = False
            connection_logged = False

            for char in iter(lambda: self.process.stdout.read(1), ""):
                if self.process.poll() is not None:
                    break

                output_buffer += char

                if output_buffer.endswith("anything else to view:"):
                    line_to_log = output_buffer.strip()
                    self.log(line_to_log, "VPN")
                    self.log("Certificate prompt detected, sending 'yes'...", "INFO")
                    try:
                        self.process.stdin.write("yes\n")
                        self.process.stdin.flush()
                        output_buffer = ""
                    except (IOError, BrokenPipeError):
                        break

                elif output_buffer.endswith("Password:"):
                    line_to_log = output_buffer.strip()
                    self.log(line_to_log, "VPN")
                    self.log("Password prompt detected, sending password...", "INFO")
                    try:
                        self.process.stdin.write(self.password + "\n")
                        self.process.stdin.flush()
                        self.log("Password sent successfully", "DEBUG")
                        output_buffer = ""
                    except (IOError, BrokenPipeError) as e:
                        self.log(f"Failed to send password: {e}", "ERROR")
                        break

                elif (
                    "CSTP connected" in output_buffer
                    or "Got CONNECT response" in output_buffer
                ):
                    if not connection_logged:
                        self.log("VPN connection established successfully!", "SUCCESS")
                        connection_logged = True
                        connected = True

                elif (
                    "auth failed" in output_buffer.lower()
                    or "authentication failed" in output_buffer.lower()
                ):
                    self.log("Authentication failed!", "ERROR")
                    return False

                elif (
                    "connection closed" in output_buffer.lower()
                    or "connection terminated" in output_buffer.lower()
                ):
                    self.log("VPN connection closed/terminated", "WARNING")
                    connected = False

                if char == "\n":
                    line = output_buffer.strip()
                    if line:
                        self.log(line, "VPN")
                    output_buffer = ""

            if connected:
                self.log("VPN is now connected and running", "SUCCESS")

                self.process.wait()
            else:
                return_code = self.process.wait()
                self.log(f"Connection process ended with code {return_code}", "ERROR")
                return False

        except FileNotFoundError:
            self.log("openconnect not found. Please install it first.", "ERROR")
            self.log(
                "Install with: apt-get install openconnect (Debian/Ubuntu) or apk add openconnect (Alpine)",
                "ERROR",
            )
            return False
        except Exception as e:
            self.log(f"Connection failed: {str(e)}", "ERROR")
            return False

    def disconnect(self):
        if self.process and self.process.poll() is None:
            self.log("Disconnecting VPN...", "INFO")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.log("VPN disconnected", "INFO")


def main():
    print("=" * 60)
    print("Cisco AnyConnect VPN CLI Client")
    print("=" * 60)
    print()

    if os.geteuid() != 0:
        print("ERROR: This script must be run as root/sudo")
        print("Usage: sudo python3 connect_cisco.py")
        sys.exit(1)

    server = os.getenv("VPN_SERVER")
    username = os.getenv("VPN_USERNAME")
    password = os.getenv("VPN_PASSWORD")

    if not all([server, username, password]):
        print("ERROR: Missing VPN configuration!")
        print()
        print("Please set the following environment variables:")
        print("  - VPN_SERVER (e.g., vpn.example.com)")
        print("  - VPN_USERNAME")
        print("  - VPN_PASSWORD")
        print()
        print("You can set them in the .env file:")
        print("  1. Copy .env.example to .env")
        print("  2. Edit .env and set your credentials")
        print("  3. Run: docker-compose up -d")
        sys.exit(1)

    retry_count = 0
    max_retries = int(os.getenv("MAX_RETRIES", "999"))
    retry_delay = int(os.getenv("RETRY_DELAY", "5"))

    print(f"Configuration:")
    print(f"  Max Retries: {max_retries}")
    print(f"  Retry Delay: {retry_delay}s")
    print()

    while retry_count < max_retries:
        try:
            if retry_count > 0:
                print()
                print("=" * 60)
                print(f"Reconnection attempt {retry_count}/{max_retries}")
                print(f"Waiting {retry_delay} seconds before reconnecting...")
                print("=" * 60)
                time.sleep(retry_delay)

            client = CiscoVPNClient(server, username, password)

            result = client.connect()

            if result == False:
                print()
                print("Authentication failed. Please check your credentials.")
                sys.exit(1)

            print()
            print("VPN connection dropped. Attempting to reconnect...")
            retry_count += 1

        except KeyboardInterrupt:
            print("\n\nReceived interrupt signal")
            if "client" in locals():
                client.disconnect()
            sys.exit(0)
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            retry_count += 1
            if retry_count < max_retries:
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                sys.exit(1)

    print()
    print(f"Maximum retry attempts ({max_retries}) reached. Exiting.")
    sys.exit(1)


if __name__ == "__main__":
    main()

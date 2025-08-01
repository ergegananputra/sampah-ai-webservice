#!/usr/bin/env python3
"""
Script untuk generate self-signed SSL certificate
"""
import os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from datetime import datetime, timedelta, timezone
import socket
import ipaddress

def get_local_ip():
    """Get local IP address"""
    try:
        # Connect to a remote server to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "192.168.1.100"  # Fallback IP

def generate_self_signed_cert():
    """Generate self-signed certificate untuk HTTPS"""
    
    # Create directories
    os.makedirs("ssl", exist_ok=True)
    
    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Get local IP
    local_ip = get_local_ip()
    print(f"🌐 Generating certificate for IP: {local_ip}")
    
    # Create certificate
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "ID"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Jakarta"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Jakarta"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Sampah AI"),
        x509.NameAttribute(NameOID.COMMON_NAME, local_ip),
    ])
    
    # Create certificate builder
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        private_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.now(timezone.utc)
    ).not_valid_after(
        datetime.now(timezone.utc) + timedelta(days=365)  # Valid for 1 year
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.DNSName("*.localhost"),
            x509.IPAddress(ipaddress.IPv4Address(local_ip)),
            x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
        ]),
        critical=False,
    ).sign(private_key, hashes.SHA256())
    
    # Write private key
    with open("ssl/private_key.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Write certificate
    with open("ssl/certificate.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    
    print("✅ SSL Certificate berhasil dibuat!")
    print(f"📁 Private key: ssl/private_key.pem")
    print(f"📁 Certificate: ssl/certificate.pem")
    print(f"🌐 Server akan bisa diakses di: https://{local_ip}:8000")
    print(f"🏠 Local access: https://localhost:8000")
    print("\n⚠️  PENTING:")
    print("   - Browser akan menampilkan warning 'Not Secure'")
    print("   - Klik 'Advanced' → 'Proceed to [IP] (unsafe)'")
    print("   - Atau tambahkan certificate sebagai trusted di browser")
    
    return local_ip

if __name__ == "__main__":
    print("🔐 Generating Self-Signed SSL Certificate...")
    generate_self_signed_cert()

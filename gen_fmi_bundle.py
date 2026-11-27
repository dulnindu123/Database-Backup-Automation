"""
Example Tenant Bundle Generator
=============================================================================
Demonstrates generating and verifying an Ed25519-signed tenant configuration
bundle (bundle.json) using admin.sign_bundle.

Before running, provide your offline Ed25519 private signing key via the
SIGNING_KEY_PATH environment variable and update the placeholder paths/values.
"""
import json
import os
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from admin.sign_bundle import build_bundle, sign_bundle, verify_bundle


def main() -> None:
    signing_key_path = os.environ.get("SIGNING_KEY_PATH")
    if not signing_key_path:
        raise RuntimeError("Set SIGNING_KEY_PATH to your offline Ed25519 private key PEM file.")

    priv_pem = Path(signing_key_path).read_bytes()
    priv = serialization.load_pem_private_key(priv_pem, password=None)
    pub = priv.public_key()

    p_pem = Path("backup_public.pem").read_text(encoding="utf-8")
    e_pem = Path("escrow_public.pem").read_text(encoding="utf-8")

    broker_url = os.environ.get(
        "BROKER_URL",
        "https://script.google.com/macros/s/YOUR_DEPLOYMENT_ID/exec",
    )
    slug = os.environ.get("CUSTOMER_SLUG", "acme-corp")
    enroll_code = os.environ.get("ENROLL_CODE", "AcmeCorp@example.com")

    bundle_payload = build_bundle(slug, broker_url, p_pem, e_pem, enroll_code=enroll_code)
    b64, sig = sign_bundle(priv, bundle_payload)

    verified = verify_bundle(pub, b64, sig, expect_customer=slug)
    print("Successfully verified signed bundle!")
    print("Customer:", verified["customer"])
    print("Broker URL:", verified["broker_url"])

    bundle_data = {
        "BUNDLE_B64": b64,
        "SIGNATURE_B64": sig,
    }
    Path("bundle.json").write_text(json.dumps(bundle_data, indent=2), encoding="utf-8")
    print("Wrote signed bundle to bundle.json")


if __name__ == "__main__":
    main()

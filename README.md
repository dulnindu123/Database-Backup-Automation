<div align="center">
  <img src="docs/images/app_icon.png" alt="Enterprise Database Cloud Backup Logo" width="110" />
  <h1>Enterprise Database Cloud Backup &amp; Maintenance Suite</h1>
  <p><strong>Zero-Trust Disaster Recovery, Automated SQL Maintenance &amp; Multi-Tenant Telemetry · v5.0.1</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Version-v5.0.1-2563eb?style=for-the-badge&logo=git&logoColor=white" alt="Version v5.0.1" />
    <img src="https://img.shields.io/badge/Python-3.10+-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/Encryption-AES--256--GCM%20%2B%20RSA--4096-059669?style=for-the-badge&logo=lock&logoColor=white" alt="AES-256-GCM + RSA-4096" />
    <img src="https://img.shields.io/badge/PowerShell%20Agent-%3C30%20KB%20Zero--Dep-239120?style=for-the-badge&logo=powershell&logoColor=white" alt="Pure PowerShell Agent" />
    <img src="https://img.shields.io/badge/SQL%20Server-2000%E2%80%932022-cc2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white" alt="Microsoft SQL Server" />
    <img src="https://img.shields.io/badge/Architecture-Zero--Trust%20Broker-7c3aed?style=for-the-badge&logo=googlecloud&logoColor=white" alt="Zero-Trust Cloud Broker" />
  </p>

  <p>
    <a href="#-architecture--zero-trust-topology">Architecture</a> •
    <a href="#-interface--workflow-preview">Screenshots</a> •
    <a href="#-deployment-tracks">Deployment Tracks</a> •
    <a href="#-security--cryptographic-design">Security Design</a> •
    <a href="#-quick-start">Quick Start</a> •
    <a href="#-documentation">Documentation</a>
  </p>
</div>

---

## Overview

**Enterprise Database Cloud Backup & Maintenance Suite** is a production-grade, zero-trust disaster recovery and database operations platform for **Microsoft SQL Server** across multi-tenant Windows environments.

Designed to defend against ransomware and endpoint compromise, the platform enforces strict client-side cryptographic isolation:
- Client hosts hold **public keys only** and can never decrypt stored backups.
- Backups are streamed in **64 KiB AES-256-GCM authenticated chunks** inside a custom `.dbk2` container wrapped with **dual 4096-bit RSA-OAEP keys** (Primary + per-tenant Escrow).
- All cloud transfers route through a stateless **Google Apps Script Zero-Trust Broker**, eliminating client-side OAuth credentials and preventing cross-tenant access.
- Administrative recovery tools operate strictly **air-gapped** from production servers.

---

## Interface & Workflow Preview

<div align="center">
  <img src="docs/images/app_workflow_walkthrough.gif" alt="Application Workflow Walkthrough" width="760" />
  <p><em>End-to-end backup execution, encryption, cloud upload, and live telemetry workflow</em></p>
</div>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/01_dashboard_execution.png" alt="Dashboard Execution" />
      <br /><sub><b>Dashboard &amp; One-Click Backup Execution</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/02_live_execution_logs.png" alt="Live Execution Logs" />
      <br /><sub><b>Real-Time Execution &amp; Telemetry Console</b></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/03_unattended_scheduler.png" alt="Unattended Scheduler" />
      <br /><sub><b>Windows Task Scheduler Integration</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/04_setup_wizard_start.png" alt="Signed Setup Wizard" />
      <br /><sub><b>Ed25519-Verified Graphical Setup Wizard</b></sub>
    </td>
  </tr>
</table>

---

## Deployment Tracks

| Track | Artifact | Target Environment | Highlights |
| :--- | :--- | :--- | :--- |
| **1. Desktop Suite & Setup Wizard** | `Setup_DatabaseBackup.exe`<br>`DatabaseBackupApp.exe` | Windows 10/11 &amp; Windows Server 2012 R2–2025 | Multithreaded CustomTkinter GUI, Ed25519 signature verification, machine-scoped DPAPI vault, Windows Task Scheduler (`NT AUTHORITY\SYSTEM`), one-click database restore. |
| **2. Pure PowerShell Agent** | `shell_client/` | Windows Server 2008 R2–2025, Windows 7–11, 32-bit x86, Server Core | **Zero Python dependency**, **zero compiled binaries**, **&lt;30 KB footprint**. Uses native .NET cryptography (`RSACng`, `AesGcm`), DPAPI, and enforces TLS 1.2. |
| **3. Headless CLI** | `cli_app.py` / `DatabaseBackupCLI.exe` | CI/CD, DevOps, &amp; Automated Batch Jobs | Scriptable headless interface with exit-code telemetry, preflight checks, and automated remediation flags. |

---

## Architecture & Zero-Trust Topology

```mermaid
flowchart TD
    subgraph ClientHost ["Client Database Server (Public Keys Only)"]
        SQL[("Microsoft SQL Server\n(2000 – 2022)")]
        CoreEngine["Backup Engine\n(Desktop GUI / CLI / PowerShell Agent)"]
        DPAPI["Windows DPAPI Vault\n(Machine-Scoped Token)"]
        PubKeys["RSA-4096 Public Keys\n(Primary + Tenant Escrow)"]

        SQL -->|Native Backup| CoreEngine
        CoreEngine -->|Deflate L9| ZipArchive[".zip Archive"]
        ZipArchive -->|Streaming AES-256-GCM\n+ Dual RSA-OAEP| DBK2[".dbk2 Container"]
        DPAPI -.->|Machine Auth| CoreEngine
        PubKeys -.->|Encrypt Only| CoreEngine
    end

    subgraph CloudBroker ["Zero-Trust Cloud Broker (Google Apps Script)"]
        Broker["Stateless Upload Broker\n(Code.gs)"]
        Drive["Tenant-Isolated Google Drive\n(Canonical Folder Enforcement)"]
        Sheets["Master Telemetry &amp; Audit Sheet\n(Backups · Cleanup · Performance)"]
        Sentinel["Missed-Backup SLA Sentinel\n(Schedule-Aware Hourly Monitor)"]

        CoreEngine -->|1. Authenticate &amp; Pull Signed Policy| Broker
        Broker -->|2. Issue Resumable Upload URI| CoreEngine
        CoreEngine -->|3. Stream Encrypted Chunks| Drive
        Broker -->|4. Record Audit Telemetry| Sheets
        Sentinel -->|5. Overdue SLA Alert| Alerts["Security &amp; Ops Alerts"]
    end

    subgraph AirGappedRecovery ["Air-Gapped Disaster Recovery"]
        AdminTool["Admin Recovery Suite\n(admin_recovery_tool/)"]
        PrivKeys["Offline Private Keys\n(Never Deployed to Clients)"]

        Drive -.->|Download .dbk2| AdminTool
        PrivKeys -->|Decrypt &amp; Verify AAD| AdminTool
        AdminTool -->|Restore .bak| TargetSQL[("Target SQL Server")]
    end
```

---

## Security & Cryptographic Design

- **Custom `.dbk2` Authenticated Streaming Format (`crypto_stream.py`):**
  - Splits archives into **64 KiB chunks** encrypted with **AES-256-GCM** using a random 8-byte nonce prefix + 4-byte monotonic chunk counter.
  - Binds header context (`DB_NAME`, `FILE_NAME`, `HOST_NAME`, `UTC_TIMESTAMP`) into every chunk's **Additional Authenticated Data (AAD)** along with a terminal flag to prevent truncation, reordering, or cross-host substitution attacks.
  - Wraps the symmetric AES-256 key for **1–8 recipients** using **RSA-OAEP (minimum 3072-bit, 4096-bit default)** with Primary + per-tenant Escrow keys.
  - Atomic decryption with immediate temporary file cleanup on any GCM tag verification failure.
- **Server-Side Folder Enforcement:** The Cloud Broker resolves each tenant's `canonicalFolderId` strictly from the authenticated token record; any client-supplied folder override is ignored and logged.
- **Zero Client Secrets:** Plaintext database credentials and SMTP secrets are forbidden in `config.json` (automatically scrubbed on startup). SQL credentials resolve from externalized `SQLPara.txt` or machine-scoped Windows DPAPI vaults (`CRYPTPROTECT_LOCAL_MACHINE`).
- **Signed Policy & Ed25519 Bundles:** Clients verify Ed25519-signed configuration bundles (`bundle.json`) and enforce server-signed encryption policies with fail-closed escrow preflight checks (`preflight.py`).
- **Intelligent Tiered SQL Maintenance:** Dynamic index health evaluation skips `<5%` fragmentation, runs online `REORGANIZE` for `5–30%` (zero downtime), and schedules `REBUILD` for `>30%` strictly during configured off-peak windows.
- **Missed-Backup SLA Sentinel:** Schedule-aware Apps Script monitor evaluates per-tenant backup freshness, grace windows, and planned maintenance snoozes, dispatching alerts when SLA thresholds are breached.

---

## Operating System & Database Compatibility

| Component | Supported Versions | Recommended Track |
| :--- | :--- | :--- |
| **Modern Windows** | Windows Server 2025, 2022, 2019, 2016 · Windows 11, 10 (64-bit) | Track 1 (`Setup_DatabaseBackup.exe`) |
| **Legacy Windows** | Windows Server 2012, 2012 R2 · Windows 8.1 | Track 1 or Track 2 (`shell_client/`) |
| **Vintage / 32-Bit Windows** | Windows Server 2008 R2 SP1 · Windows 7 SP1 · 32-bit x86 | Track 2 (`shell_client/`) |
| **Microsoft SQL Server** | SQL Server 2022 down to 2000 (auto-detects ODBC 18 / `sqlcmd` / `osql`) | All Tracks |

---

## Repository Structure

```text
Database-Backup-Automation/
├── app_gui.py                    # Multithreaded CustomTkinter Windows desktop UI
├── backup_core.py                # Core SQL backup, tiered maintenance, restore & telemetry engine
├── crypto_stream.py              # .dbk2 streaming AES-256-GCM + dual RSA-4096 encryption engine
├── broker_client.py              # Zero-Trust Cloud Broker HTTP client & resumable uploader
├── auto_backup.py                # Unattended Task Scheduler runner
├── cli_app.py                    # Headless CLI for scripting & DevOps pipelines
├── preflight.py                  # Fail-closed security & escrow key preflight validator
├── installer_gui.py              # Ed25519-verified graphical setup wizard
├── Code.gs                       # Google Apps Script Zero-Trust Cloud Broker & SLA Sentinel
├── shell_client/                 # Zero-dependency <30 KB pure PowerShell backup agent
├── admin/                        # Ed25519 bundle signing & tenant provisioning utilities
├── admin_recovery_tool/          # Air-gapped administrative decryption & recovery suite
├── Tools/                        # Multi-tenant batch onboarding & helper scripts
├── tests/                        # Unit and integration tests
├── run_security_audit_tests.py   # Automated cryptographic & security audit test suite
└── docs/                         # Master Word manuals & interface screenshots
```

---

## Quick Start

### 1. Run from Source (Development & Testing)
```bash
git clone https://github.com/dulnindu123/Database-Backup-Automation.git
cd Database-Backup-Automation
pip install -r requirements.txt
```

Run the automated security audit suite to verify `.dbk2` encryption framing, GCM tamper detection, and fail-closed policies:
```bash
python run_security_audit_tests.py
```

Launch the desktop GUI:
```bash
python app_gui.py
```

### 2. Deploy the Lightweight PowerShell Agent (Headless / Legacy Servers)
```powershell
# Run in an elevated PowerShell prompt (Administrator)
Set-ExecutionPolicy Bypass -Scope Process -Force
cd shell_client
.\install_agent.ps1
```

### 3. Configure the Cloud Broker
1. Create a Google Apps Script project and paste `Code.gs`.
2. Set `SPREADSHEET_ID` and `ROOT_FOLDER_ID` (or configure `BROKER_SPREADSHEET_ID` and `ALERT_RECIPIENTS` in **Script Properties**).
3. Deploy as a **Web App** and generate a signed tenant `bundle.json` using `admin/sign_bundle.py`.

---

## Documentation

- **[Master System Specification & Manual (v5.0.1)](ENTERPRISE_DATABASE_BACKUP_V5_MASTER_SPECIFICATION_AND_MANUAL.docx)** — Complete 50+ page architectural specification, cryptographic framing reference, broker protocol, and disaster recovery runbook.
- **[Client Installation & Operations Guide](CLIENT_INSTALLATION_AND_OPERATIONS_GUIDE.docx)** — Illustrated step-by-step installation, configuration, and operator field guide.
- **[Quick Setup Reference](READ_ME_FIRST.txt)** — Plain-text quick start for field technicians.

---

## Author

**Dulnindu Saranga** · [GitHub](https://github.com/dulnindu123)

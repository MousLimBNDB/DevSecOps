# 🛡️ Vulnerable IAM System: A DevSecOps Playground

Welcome to the **DevSecOps Playground**! This repository contains a deliberately vulnerable Identity and Access Management (IAM) application built with Python and PySide6. 

While the application functions as a university identity manager, its true purpose is to serve as a **learning environment for DevSecOps methodologies**. It contains intentional security flaws (like hardcoded credentials and permissive infrastructure configurations) designed to be caught by automated security scanning tools.

---

## 🚀 Running the Application

You can run this application natively on your machine or inside a containerized Docker environment.

### Option A: Run Without Docker (Native Python)
*Best for fast UI testing on Windows.*

1. **Install Dependencies:**
   Ensure you have Python 3.11+ installed. Install the dependencies using `uv` or `pip`:
   ```bash
   pip install -e .
   ```
2. **Run the Application:**
   ```bash
   python main.py
   ```

### Option B: Run With Docker
*Best for testing containerization and infrastructure security.*

1. **Build the Docker Image:**
   ```bash
   docker build -t iam-system-app .
   ```
2. **Run the Container (Windows GUI Forwarding):**
   *Note: To see the UI from Docker on Windows, you need an X-Server like VcXsrv running.*
   ```bash
   docker run --rm -e DISPLAY=host.docker.internal:0 -v "${PWD}/database:/app/database" iam-system-app
   ```

---

## 🔒 DevSecOps Toolchain

This project demonstrates the implementation of three critical DevSecOps tools. These tools automate security testing across different stages of the CI/CD pipeline, ensuring vulnerabilities are caught *before* deployment ("Shifting Left").

### 1. Horusec (SAST: Static Application Security Testing)
**What it does:** Horusec analyzes raw source code to find bad coding practices, hardcoded secrets, and logic flaws without executing the application.
**Why we use it:** To catch developers committing passwords (like `AdminPassword123!`) or API keys into version control.

**How to run it:**
```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v "${PWD}:/src" \
  horuszup/horusec-cli:v2.9.0-beta.3 horusec start -p /src -D > horusec_report.txt
```

### 2. Checkov (IaC: Infrastructure as Code Security)
**What it does:** Checkov scans cloud infrastructure configurations (like Terraform, Kubernetes, and Dockerfiles) for security misconfigurations.
**Why we use it:** To ensure our `Dockerfile` follows best practices. For example, it will flag our Dockerfile for running as the highly-privileged `root` user instead of a restricted user.

**How to run it:**
```bash
docker run --rm -v "${PWD}:/work" bridgecrew/checkov -d /work > checkov_report.txt
```

### 3. Trivy (SCA: Software Composition Analysis)
**What it does:** Trivy scans compiled container images and file systems for known vulnerabilities (CVEs) in OS packages and language-specific dependencies.
**Why we use it:** Modern applications rely heavily on open-source libraries. Trivy ensures our base image (`python:3.11-slim`) and third-party Python packages don't contain public exploits.

**How to run it:**
*(Ensure you have built the `iam-system-app` Docker image first!)*
```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy image iam-system-app > trivy_report.txt
```

---

## 🎯 Security Goals
By integrating these tools into an automated CI/CD pipeline (like GitHub Actions), we achieve:
1. **Early Detection:** Finding bugs when they are cheap to fix, not when they are expensive to recover from.
2. **Automation:** Eliminating human error by making security checks mandatory on every code commit.
3. **Defense in Depth:** Securing the application at the Code layer (Horusec), the Infrastructure layer (Checkov), and the Dependency layer (Trivy).
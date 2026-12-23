# GreenGrid Ansible Phase 3

This Ansible project configures the existing Ubuntu EC2 instance at `13.234.114.75`. It does not create AWS resources, deploy the Flask application, configure GitHub Actions, or install Prometheus/Grafana.

## Folder purposes

- `ansible.cfg` enables strict SSH host-key verification and selects the local inventory and roles.
- `inventory.ini` defines the existing EC2 instance and `ubuntu` SSH user.
- `playbook.yml` applies the `greengrid` role.
- `requirements.yml` documents the role/collection dependencies. This implementation uses built-in Ansible modules.
- `roles/greengrid/defaults/main.yml` contains reusable application and directory values.
- `roles/greengrid/tasks/main.yml` updates the server, adds the official Docker repository, installs Docker, creates directories, and writes the environment file.
- `roles/greengrid/handlers/main.yml` provides an optional Docker restart handler.
- `roles/greengrid/templates/greengrid.env.j2` creates `/etc/greengrid/greengrid.env`.

## SSH key configuration

The private key is not stored in this repository or in Ansible variables. Set its local path in an environment variable before running SSH or Ansible:

```bash
export GREENGRID_SSH_KEY=/full/path/to/sachin_s_key
chmod 400 "$GREENGRID_SSH_KEY"
```

## Host-key verification

Do not disable `host_key_checking`. On the local Ubuntu machine, first collect the host key for review:

```bash
ssh-keyscan -H 13.234.114.75
```

This output is key material, not a guarantee that it belongs to the EC2 instance. Compare its SHA-256 fingerprint with a trusted record where possible, such as a fingerprint obtained from the server through an approved trusted console session. After confidence is established:

```bash
ssh-keyscan -H 13.234.114.75 >> ~/.ssh/known_hosts
ssh-keygen -F 13.234.114.75
```

Then run an interactive SSH connection:

```bash
ssh -i "$GREENGRID_SSH_KEY" ubuntu@13.234.114.75
```

Before accepting a key in the SSH prompt, confirm the displayed fingerprint matches the approved EC2 host key. Exit with `exit`.

If Ansible reports `REMOTE HOST IDENTIFICATION HAS CHANGED`, stop and investigate. Do not resolve it by changing `host_key_checking` to False.

## Install Ansible

Run on the local Ubuntu environment:

```bash
sudo apt update
sudo apt install -y ansible
ansible --version
```

## Navigate and verify

Navigate to this directory:

```bash
cd /path/to/GreenGrid/ansible
```

Verify direct SSH:

```bash
ssh -i "$GREENGRID_SSH_KEY" ubuntu@13.234.114.75
```

Successful SSH should open an Ubuntu shell. Exit with `exit`.

Test Ansible connectivity:

```bash
ansible -i inventory.ini all -m ping -e "ansible_ssh_private_key_file=$GREENGRID_SSH_KEY"
```

Expected result:

```text
greengrid-server | SUCCESS => {
    "ping": "pong"
}
```

## Run the playbook

Check syntax:

```bash
ansible-playbook -i inventory.ini playbook.yml --syntax-check -e "ansible_ssh_private_key_file=$GREENGRID_SSH_KEY"
```

Run it:

```bash
ansible-playbook -i inventory.ini playbook.yml -e "ansible_ssh_private_key_file=$GREENGRID_SSH_KEY"
```

Run it a second time to demonstrate idempotency:

```bash
ansible-playbook -i inventory.ini playbook.yml -e "ansible_ssh_private_key_file=$GREENGRID_SSH_KEY"
```

On the second run, correctly configured resources should report `changed=0` for that role. Package or repository metadata tasks may still report changes only when the package system discovers a real update.

## Server verification

Run these after the playbook through SSH:

```bash
ssh -i "$GREENGRID_SSH_KEY" ubuntu@13.234.114.75
```

Docker:

```bash
docker --version
docker compose version
sudo systemctl is-active docker
sudo systemctl is-enabled docker
```

Packages:

```bash
dpkg -l ca-certificates curl git python3 python3-pip python3-venv
docker info
```

Directories and environment file:

```bash
sudo find /opt/greengrid -maxdepth 2 -printf '%M %u:%g %p\n'
sudo find /etc/greengrid -maxdepth 2 -printf '%M %u:%g %p\n'
sudo find /var/backups/greengrid -maxdepth 2 -printf '%M %u:%g %p\n'
sudo stat -c '%A %U:%G %n' /etc/greengrid/greengrid.env
sudo cat /etc/greengrid/greengrid.env
```

Expected environment content:

```text
APP_VERSION=v1.0.0
PORT=5000
SIMULATE_FAILURE=false
```

Expected file permission:

```text
-rw-r----- root ubuntu /etc/greengrid/greengrid.env
```

## Docker access for future GitHub Actions deployment

The playbook does not add `ubuntu` or another user to the `docker` group. Docker socket access effectively grants high-level host control and should be treated as sensitive.

For a future deployment, use an approved least-privilege mechanism rather than exposing Docker port `2375` or the Docker daemon publicly. Good options are:

- A private runner or approved bastion that SSHs to the EC2 instance and runs deployment commands under a restricted sudo policy.
- A dedicated deployment account with narrowly scoped sudo permission for a fixed deployment script that performs Docker Compose operations.
- A CI/CD architecture that pulls and executes images through an approved mechanism and never grants unrestricted shell access.

The private SSH key must remain a GitHub encrypted secret and must not be committed to the repository.

## Docker environment loading

Future Docker deployment can load the environment file with Docker Compose:

```yaml
services:
  greengrid:
    env_file:
      - /etc/greengrid/greengrid.env
```

Or with `docker run`:

```bash
docker run --env-file /etc/greengrid/greengrid.env ...
```

Application source deployment should use `/opt/greengrid/deploy`. Configuration remains under `/etc/greengrid`, and backup storage is `/var/backups/greengrid`.

## Screenshot evidence

Capture these screenshots:

1. Successful `ansible -i inventory.ini all -m ping` result.
2. Successful playbook execution with the recap summary.
3. Second playbook execution showing `changed=0` or a low stable change count.
4. `docker --version` output.
5. `docker compose version` output.
6. `sudo systemctl is-active docker` and `sudo systemctl is-enabled docker` output.
7. `/opt/greengrid` directory structure.
8. `/etc/greengrid/greengrid.env` permissions and content.

## Cleanup limitation

This phase does not destroy EC2 or S3 resources. Existing Terraform infrastructure remains unchanged.

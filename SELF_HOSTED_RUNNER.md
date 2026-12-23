# GreenGrid Secure Deployment Runner

The EC2 security group allows SSH only from `103.178.166.141/32`. GitHub-hosted runners cannot use this restricted source address. GitHub Actions deployment must therefore run on a self-hosted runner whose outbound public IP is that approved address.

## One-time runner setup

1. Open the GitHub repository.
2. Go to **Settings > Actions > Runners > New self-hosted runner**.
3. Choose **Linux** and **x64**.
4. Copy the generated download, configure, and registration commands.
5. Run them on the machine with public IP `103.178.166.141`.

When configuring the runner, assign these labels:

```text
greengrid-deploy
```

A common configure command is:

```bash
./config.sh --url https://github.com/Sachin-T41/Greengrid --token <REGISTRATION_TOKEN> --labels greengrid-deploy --name greengrid-deploy
```

Install it as a persistent service:

```bash
sudo ./svc.sh install
sudo ./svc.sh start
sudo ./svc.sh status
```

The registration token is temporary and must not be committed to GitHub.

## Required GitHub Secrets

Configure these repository secrets:

- `EC2_HOST`: `13.234.114.75`
- `EC2_USER`: `ubuntu`
- `EC2_SSH_KEY`: the private EC2 key matching `greengrid-key`

The private key content must not be committed to source control.

## Verify runner access

On the self-hosted runner:

```bash
ssh -i /approved/private/key/path -o StrictHostKeyChecking=yes ubuntu@13.234.114.75
```

The SSH connection must succeed before starting the workflow.

## Deployment behavior

The workflow test job runs on a GitHub-hosted runner.

The deployment job runs only on a runner with all labels:

```text
self-hosted
linux
greengrid-deploy
```

The runner creates a temporary SSH key file from the `EC2_SSH_KEY` secret, verifies the EC2 host key, uploads the deployment archive, and runs Docker Compose on EC2.

## Security expectations

- Keep port 22 restricted to the approved runner public IP.
- Do not set `admin_cidr` to `0.0.0.0/0`.
- Keep the runner registration token and private key out of GitHub source code.
- Protect the runner machine and repository secrets.
- Keep the runner updated and run deployment workflows only from the approved repository.

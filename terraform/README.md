# GreenGrid AWS Infrastructure

This Terraform root module creates the low-cost AWS infrastructure for the GreenGrid Energy portal. It provisions only networking, one Ubuntu EC2 instance, and one private S3 bucket.

## Files

- `versions.tf` - Terraform and AWS provider requirements.
- `providers.tf` - AWS region and shared resource tags.
- `variables.tf` - Inputs for the module.
- `terraform.tfvars.example` - Example values; copy it to `terraform.tfvars` and customize it.
- `main.tf` - Shared local values.
- `vpc.tf` - VPC, public subnet, internet gateway, route table, and route association.
- `security.tf` - EC2 security group rules.
- `ec2.tf` - Ubuntu AMI lookup and EC2 instance.
- `s3.tf` - Private versioned encrypted bucket and logical prefixes.
- `outputs.tf` - IDs, addresses, and bucket information.
- `.gitignore` - Prevents state and variable files from being committed.

## Resources created

- One VPC using `10.0.0.0/16`.
- One public subnet using `10.0.1.0/24`.
- One internet gateway and public route table.
- One security group exposing SSH only from `admin_cidr`, plus public HTTP and HTTPS.
- One Ubuntu EC2 instance using an existing EC2 key pair.
- One private, versioned, AES-256 encrypted S3 bucket.
- S3 prefix objects named `artifacts/`, `backups/`, and `recovery/`.

No IAM roles, IAM policies, instance profiles, OIDC providers, or Systems Manager resources are created.

## Before deployment

1. Authenticate the AWS CLI for an account and region where this training lab is permitted.
2. Confirm an existing EC2 RSA or ED25519 key pair exists in `ap-south-1`.
3. Find the approved public IPv4 address that may use SSH.
4. Copy the example variables:

```powershell
cd terraform
Copy-Item terraform.tfvars.example terraform.tfvars
```

5. Edit `terraform.tfvars`. Set `key_name` to the existing key-pair name and `admin_cidr` to `<approved-public-ip>/32`.

Do not commit `terraform.tfvars`.

## Deploy

Run these commands from the `terraform` directory:

```powershell
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform output
```

Command purposes:

- `terraform init` downloads the AWS provider and initializes local state.
- `terraform fmt` formats `.tf` files consistently.
- `terraform validate` checks Terraform syntax and resource configuration.
- `terraform plan` previews infrastructure changes.
- `terraform apply` creates the infrastructure after confirmation.
- `terraform output` displays non-sensitive resource IDs and addresses.
- `terraform destroy` removes the Terraform-managed infrastructure after confirmation.

## SSH and GitHub Actions

The EC2 instance exposes SSH only to `admin_cidr`. A GitHub-hosted runner will normally use a changing public address and cannot safely use a permanent broad CIDR. Do not set `admin_cidr` to `0.0.0.0/0`.

Approved options are:

1. Open port 22 temporarily to the runner's verified public address during deployment, then remove the rule.
2. Use a restricted VPN or private tunnel approved for the training account.
3. Use an approved self-hosted runner on the private network or another controlled environment that can reach EC2 on port 22.

GitHub Actions should provide the EC2 private key from an approved encrypted secret. It should never store an AWS key or private key in Terraform, source code, or outputs.

## S3 authentication

GitHub Actions cannot upload deployment artifacts to S3 unless the account separately approves a suitable AWS authentication method and GitHub Actions has an authorized credential mechanism. This Terraform configuration does not create authentication resources.

## Cost considerations

- EC2 billing continues whenever the instance is running.
- The 20 GB gp3 root volume incurs EBS storage charges.
- Public IPv4 addressing can incur hourly charges.
- S3 storage and requests incur small usage charges.
- Internet data transfer can incur charges.

Stop or destroy the environment after the 8-hour exercise. Billing may show usage with a delay.

## Cleanup

From the `terraform` directory:

```powershell
terraform destroy
```

Review the destruction plan before typing `yes`. The local key pair is external to Terraform and must be removed separately only if it is no longer needed.

## State protection

Local state is stored locally initially. Protect `terraform.tfstate`, `*.tfstate.*`, and backups because state can contain infrastructure metadata. Do not commit state or example credentials to GitHub. Maintain an approved secure copy before destroying or moving workstations.

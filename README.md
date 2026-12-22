# Staging infrastructure (Terraform)

Deploys the signed image as a hardened container (read-only file system, no
capabilities, memory and process limits, localhost only).

The pipeline runs this automatically after the image is signed:

    terraform -chdir=infra init
    terraform -chdir=infra apply -var image=ghcr.io/OWNER/REPO@sha256:...
    terraform -chdir=infra destroy -var image=ghcr.io/OWNER/REPO@sha256:...

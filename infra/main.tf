terraform {
  required_version = ">= 1.9.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "= 3.9.0"
    }
  }
}

provider "docker" {}

variable "image" {
  description = "Image to deploy, by digest (example: ghcr.io/owner/repo@sha256:...)"
  type        = string
}

variable "host_port" {
  description = "Port on the host (only reachable from localhost)"
  type        = number
  default     = 8080
}

resource "docker_image" "app" {
  name         = var.image
  keep_locally = true
}

resource "docker_container" "app" {
  name  = "devsecops-staging"
  image = docker_image.app.image_id

  # Hardening: read-only file system, no extra privileges, small limits
  read_only     = true
  memory        = 256
  cpu_shares    = 512
 
  restart       = "no"
  security_opts = ["no-new-privileges"]

  capabilities {
    drop = ["ALL"]
  }

  # The only writable place: a small in-memory folder for the database
   tmpfs = {
    "/data" = "rw,noexec,nosuid,size=16m,mode=1777"
    "/tmp"  = "rw,noexec,nosuid,size=16m,mode=1777"
  }

  # Reachable only from the machine itself (localhost)
  ports {
    internal = 5000
    external = var.host_port
    ip       = "127.0.0.1"
  }

  healthcheck {
    test     = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/')"]
    interval = "5s"
    timeout  = "3s"
    retries  = 5
  }

  wait         = true
  wait_timeout = 60
}

output "url" {
  value = "http://127.0.0.1:${var.host_port}"
}

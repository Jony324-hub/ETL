provider "aws" {
  region     = "eu-west-2"
  access_key = var.aws_access_key
  secret_key = var.aws_secret_key
  assume_role {
    role_arn = "arn:aws:iam::360639111133:role/TerraformSSOAdminAccess"
  }
  default_tags {
    tags = {
      "managed-by" : "https://github.com/compasspathways/etl",
      "owned-by" : "Terraform"
    }
  }
}

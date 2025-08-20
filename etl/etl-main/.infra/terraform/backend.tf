terraform {
  backend "s3" {
    bucket         = "compass-tfstate-production-eu-west-2"
    key            = "etl-eu-west-2/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "etl-eu-west-2-terraform-state-lock"
    encrypt        = true
  }
}

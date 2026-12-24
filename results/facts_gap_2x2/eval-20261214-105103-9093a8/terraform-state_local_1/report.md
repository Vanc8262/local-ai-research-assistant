# What is Terraform state, and why does it need locking?

Terraform stores the `terraform.tfstate` file in a remote backend [1]. Locking the state file is necessary to prevent concurrent modifications that could lead to state corruption [1]. A DynamoDB table is commonly used to implement this locking mechanism, allowing Terraform to check for consistency before making changes [1]. The DynamoDB table acts as a lock to prevent multiple operations from running simultaneously against the same state file [2]. Some operators prefer to use S3-based locking solutions that do not require a separate DynamoDB table [3]. Native state locking was introduced in Terraform v1.10, which allows Terraform to manage `.tflock` files directly within the S3 bucket [5]. This native feature eliminates the need for an external DynamoDB table when managing Terraform state [6]. Users can enable this native locking by setting the `use_lockfile = true` option in their backend configuration [5]. Without proper locking, concurrent runs of Terraform commands could result in conflicts between different operators modifying the same state [8].

## Sources

[1] cloudposse/terraform-aws-tfstate-backend  
    https://github.com/cloudposse/terraform-aws-tfstate-backend
[2] TerraformFoundation/terraform-aws-tfstate-backend  
    https://github.com/TerraformFoundation/terraform-aws-tfstate-backend
[3] Prathameshsatyarthi123/s3statelocking  
    https://github.com/Prathameshsatyarthi123/s3statelocking
[4] Terraform state locking using DynamoDB  
    https://stackoverflow.com/questions/43209940/terraform-state-locking-using-dynamodb
[5] AkshaySiv/terraform-s3-locking-demo  
    https://github.com/AkshaySiv/terraform-s3-locking-demo
[6] AkshaySiv/terraform-s3-locking-demo  
    https://github.com/AkshaySiv/terraform-s3-locking-demo
[7] Lock and upgrade provider versions  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/configuration-language/provider-versioning
[8] Terraform State Rm: How to Remove a Resource From State File  
    https://spacelift.io/blog/terraform-state-rm

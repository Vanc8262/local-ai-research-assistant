# What is Terraform state, and why does it need locking?

### What is Terraform State?
Terraform state is a file (typically named `terraform.tfstate`) that Terraform uses to store data and metadata about your managed infrastructure and configurations [1], [7]. State can be stored locally on disk using the default local backend, or remotely using various storage options (such as Amazon S3, Consul, Google Cloud Storage, or Azure Storage) to allow for collaborative and secure infrastructure management [2], [7].

### Why Does It Need Locking?
State locking is a mechanism used to prevent simultaneous, concurrent Terraform operations (such as `terraform apply` or `terraform plan`) from being executed against the exact same state file [1], [2], [7].

Locking is necessary for several critical reasons:
* **Prevents Concurrent Modifications and State Corruption:** If multiple team members or automated pipelines attempt to modify or write to the state file at the same time, it can result in race conditions, unpredictable outcomes, conflicting writes, and severe state corruption [1], [6], [7].

### How State Locking is Implemented
Different backends handle state locking in various ways:
* **Local and Consul Backends:** The local backend uses system APIs for locking, while the Consul backend uses built-in locking APIs [2].
* **Remote Backends (e.g., AWS S3):** Traditionally, remote backends like Amazon S3 required an external mechanism—such as a DynamoDB table—to manage locks and perform consistency checks [1], [7]. However, newer versions of Terraform (v1.10 and later) introduced native S3 backend locking via the `use_lockfile = true` option, which allows Terraform to directly manage `.tflock` files within the S3 bucket itself, eliminating the requirement for a separate DynamoDB table [5].
* **HCP Terraform and Terraform Enterprise:** These platforms handle state locking automatically by default without requiring manual infrastructure setup [7].

## Sources

[1] cloudposse/terraform-aws-tfstate-backend  
    https://github.com/cloudposse/terraform-aws-tfstate-backend
[2] State Storage and Locking  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/language/state/backends
[3] Prathameshsatyarthi123/s3statelocking  
    https://github.com/Prathameshsatyarthi123/s3statelocking
[4] Terraform state locking using DynamoDB  
    https://stackoverflow.com/questions/43209940/terraform-state-locking-using-dynamodb
[5] AkshaySiv/terraform-s3-locking-demo  
    https://github.com/AkshaySiv/terraform-s3-locking-demo
[6] downneck/terraform-remote-locking  
    https://github.com/downneck/terraform-remote-locking
[7] Collaborate with Terraform  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/intro/phases/collaborate
[8] Terraform State Rm: How to Remove a Resource From State File  
    https://spacelift.io/blog/terraform-state-rm

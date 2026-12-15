# What is Terraform state, and why does it need locking?

If supported by your backend, Terraform will lock your state for all operations that could write state [1]. This prevents others from acquiring the lock and potentially corrupting your state [1]. State locking happens automatically on all operations that could write state [1]. You do not see any message that it happens [1]. If Terraform does not output a message, state locking is still occurring if your backend supports it [1]. If state locking fails, Terraform does not continue [1]. State locking is an opt-in feature of the S3 backend [2]. Locking can be enabled via S3 or DynamoDB [2]. However, DynamoDB-based locking is deprecated and will be removed in a future minor version [2]. Not all backends support locking [1]. The documentation for each backend includes details on whether it supports locking or not [1]. To protect you, the force-unlock command requires a unique lock ID [1]. This lock ID acts as a nonce, ensuring that locks and unlocks target the correct lock [1]. The force-unlock command should only be used to unlock your own lock in the situation where automatic unlocking failed [1]. If you unlock the state when someone else is holding the lock it could cause multiple writers [1]. Terraform has a force-unlock command to manually unlock the state if unlocking failed [1]. Be very careful with this command [1]. You can disable state locking for most commands with the -lock=false flag [1]. But we do not recommend it [1]. If acquiring the lock takes longer than expected, Terraform outputs a status message [1]. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed [1].

## Sources

[1] State Locking - Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/state/locking
[2] Backend Type: s3 | Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/backend/s3
[3] Terraform state locking using DynamoDB  
    https://stackoverflow.com/questions/43209940/terraform-state-locking-using-dynamodb
[4] Prathameshsatyarthi123/s3statelocking  
    https://github.com/Prathameshsatyarthi123/s3statelocking
[5] Manage resources in Terraform state  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/state/state-cli
[6] Manage resources in Terraform state  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/cli/state-cli
[7] Terraforming in popular culture  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Terraforming_in_popular_culture
[8] Lock and upgrade provider versions  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/configuration-language/provider-versioning

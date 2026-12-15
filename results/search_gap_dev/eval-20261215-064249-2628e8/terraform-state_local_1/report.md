# What is Terraform state, and why does it need locking?

Backends are responsible for storing state and providing an API for state locking [3]. If supported by your backend, Terraform will lock your state for all operations that could write state, which prevents others from acquiring the lock and potentially corrupting your state [1]. If state locking fails, Terraform does not continue [1]. You can disable state locking for most commands with the -lock=false flag, but we do not recommend it [1]. Not all backends support locking, and the documentation for each backend includes details on whether it supports locking or not [2]. Backends are responsible for storing state and providing an API for state locking [3].

Historically, Locking could be enabled via S3 or DynamoDB, though DynamoDB-based locking is deprecated and will be removed in a future minor version [7]. When using a non-local backend, Terraform will not persist the state anywhere on disk except in the case of a non-recoverable error where writing the state to the backend failed [3]. This behavior is a major benefit for backends because if sensitive values are in your state, using a remote backend allows you to use Terraform without that state ever being persisted to disk [3]. In the case of an error persisting the state to the backend, Terraform will write the state locally to prevent data loss [3]. If this happens, the end user must manually push the state to the remote backend once the error is resolved [3].

State locking is optional, despite the state being stored remotely [3]. Despite the state being stored remotely, all Terraform commands such as terraform console, the terraform state operations, terraform taint, and more will continue to work as if the state was local [3]. To enable S3 state locking, one can use the optional argument `use_lockfile` set to true [7]. The S3 backend's `use_lockfile` feature was introduced experimentally in Terraform 1.10, using S3 conditional writes to create a lock file at the start of most operations [6]. It creates a simple JSON lock file using the If-None-Match header, so the write only succeeds if the file doesn't already exist [6]. If it does, S3 returns an error and blocks the conflicting operation [6]. This is sometimes called "optimistic locking" [6]. Once S3 supported atomic "create if not exists" writes natively, the DynamoDB table became redundant [6]. Switching to S3 native locking means you don't pay for an extra DynamoDB table or its reads/writes [6]. Terraform's docs now state DynamoDB-based locking is deprecated and will be removed in a future minor version, though both can be configured simultaneously to ease migration from older Terraform versions [6].

The `use_lockfile = true` option on the S3 backend makes the DynamoDB table optional [9]. HashiCorp recognized this friction point and built native locking directly into the S3 backend [10]. The new configuration for S3 locking is cleaner [10]. The S3 backend now handles locking internally using lock files stored directly in S3 [10]. For applications that require traditional lock-acquire-release semantics, the DynamoDB Lock Client is an open-source library that implements distributed locking using a DynamoDB table as the lock store [26]. This approach is useful when you need to coordinate access to an external resource across multiple application instances [26]. The DynamoDB Lock Client uses a dedicated DynamoDB table to track locks, where each lock is represented as an item with key attributes identifying the resource, lease duration, and heartbeat [26]. Optimistic locking may use a version number to detect conflicts that occur after updates, rather than preventing them in advance [29]. Pessimistic locking, by contrast, may involve conditional updates with attributes such as lockTime and lockedBy [29]. If you unlock the state when someone else is holding the lock it could cause multiple writers [1]. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed [1]. To protect you, the force-unlock command requires a unique lock ID [1]. Terraform will output this lock ID if unlocking fails [1]. This lock ID acts as a nonce, ensuring that locks and unlocks target the correct lock [1]. State locking happens automatically on all operations that could write state, and you do not see any message that it happens [2]. If acquiring the lock takes longer than expected, Terraform outputs a status message [1]. If Terraform does not output a message, state locking is still occurring if your backend supports it [1]. Terraform has a force-unlock command to manually unlock the state if unlocking failed [1]. By 2027, 80% of multi-cloud IaC deployments will mandate 1.12+ state locking compliance [8]. Terraform 1.12 reduces state conflict-related incidents by 94% in multi-cloud environments per internal HashiCorp benchmarks [8]. Eliminating conflict-driven rollbacks saves enterprise teams an average of $142k annually in wasted engineering hours [8].

## Sources

[1] State Locking - Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/state/locking
[2] State: Locking | Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/state/locking
[3] State Storage and Locking - Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/state/backends
[4] Terraform state locking using DynamoDB  
    https://stackoverflow.com/questions/43209940/terraform-state-locking-using-dynamodb
[5] Prathameshsatyarthi123/s3statelocking  
    https://github.com/Prathameshsatyarthi123/s3statelocking
[6] Why are dynamodb tables no longer used for state-locking but rather "use_lockfile" in terraform backend set up. The short version AWS added conditional writes to S3 (the If-None-Match header on… | William Akuffo  
    https://www.linkedin.com/posts/william-akuffo-2a82a0293_why-are-dynamodb-tables-no-longer-used-for-activity-7487907407084552192-0lPc
[7] Backend Type: s3 | Terraform | HashiCorp Developer  
    https://developer.hashicorp.com/terraform/language/backend/s3
[8] Internals: How Terraform 1.12 State Locking Prevents 2026 Multi-Cloud Deploy Conflicts — johal.in  
    https://johal.in/internals-terraform-112-state-locking-prevents-2026-multi-cloud
[9] Terraform S3 Native State Locking: Migration Lessons · 72Technologies  
    https://www.72technologies.com/blog/terraform-s3-native-state-locking-lessons
[10] The Terraform State Locking Migration You Need to Know About  
    https://dzone.com/articles/terraform-state-locking-migration-dynamodb
[11] Connect to HCP Terraform  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/cli/cloud/settings
[12] S3  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/language/backend/s3
[13] terraform providers lock command  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/cli/commands/providers/lock
[14] Does terraform module need "dependency lock file"?  
    https://stackoverflow.com/questions/76974437/does-terraform-module-need-dependency-lock-file
[15] Lock and upgrade provider versions  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/configuration-language/provider-versioning
[16] Lock and upgrade provider versions  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/tutorials/1-0/provider-versioning
[17] bananocha/TF-script  
    https://github.com/bananocha/TF-script
[18] Terraforming in popular culture  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Terraforming_in_popular_culture
[19] Terraforming  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Terraforming
[20] The public officials who need locking up  
    https://www.jonathan-cook.net/blog/2015-02-10/the-public-officials-who-need-locking-up/
[21] Do Kwon  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Do_Kwon
[22] michael-ortiz/terraform-aws-s3-audio-pii-guardian  
    https://github.com/michael-ortiz/terraform-aws-s3-audio-pii-guardian
[23] Terra (blockchain)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Terra_(blockchain)
[24] Seven Sisters Solar Project  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Seven_Sisters_Solar_Project
[25] Amazon DynamoDB  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Amazon_DynamoDB
[26] Distributed locking with the DynamoDB Lock Client  
    https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/BestPractices_DistributedLocking.html
[27] Optimistic locking with version number - Amazon DynamoDB  
    https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/BestPractices_OptimisticLocking.html
[28] Building Distributed Locks with the DynamoDB Lock Client  
    https://aws.amazon.com/blogs/database/building-distributed-locks-with-the-dynamodb-lock-client/
[29] Amazon DynamoDB  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Amazon_DynamoDB
[30] Integrating DynamoDB with Amazon S3  
    https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/S3forDynamoDB.html

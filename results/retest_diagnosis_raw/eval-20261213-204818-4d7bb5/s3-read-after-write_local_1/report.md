# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

Amazon S3 delivers strong read-after-write consistency automatically for all applications, without changes to performance or availability [1]. After a successful write of a new object, or an overwrite or delete of an existing object, any subsequent read request immediately receives the latest version of the object [1]. S3 also provides strong consistency for list operations, so after a write, you can immediately perform a listing of the objects in a bucket with any changes reflected [1]. For all existing and new objects, and in all regions, all S3 GET, PUT, and LIST operations return the latest version immediately following a write [1]. Amazon S3 delivers strong read-after-write consistency automatically for all applications, without changes to performance or availability, without sacrificing regional isolation for applications, and at no additional cost [1]. With strong consistency, S3 simplifies the migration of on-premises analytics workloads by removing the need to make changes to applications [1]. Strong consistency reduces costs by removing the need for extra infrastructure to provide strong consistency [1].

## Sources

[1] Amazon S3 Strong Consistency  
    https://aws.amazon.com/s3/consistency/
[2] Amazon S3 Glacier  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Amazon_S3_Glacier
[3] An Evaluation of Amazon's Grid Computing Services: EC2, S3, and SQS  
    http://nrs.harvard.edu/urn-3:HUL.InstRepos:24829568
[4] yashsheth46/MobileCloudCache  
    https://github.com/yashsheth46/MobileCloudCache
[5] S3  
    http://127.0.0.1:8090/content/devdocs_en_terraform_2026-10/language/backend/s3
[6] Using Lightweight Formal Methods to Validate a Key-Value Storage Node in Amazon S3  
    https://doi.org/10.1145/3477132.3483540
[7] Wuling Hongguang S3  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Wuling_Hongguang_S3
[8] Digitalisation in Your Organisation: Amazon Simple Storage Service (S3) and the AWS Digital Platform  
    https://doi.org/10.5281/zenodo.19032518

# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

Amazon S3 provides "read-after-first write" consistency for newly created objects [1]. Regarding overwritten objects, if you access an object by key alone, the result you receive is eventually consistent [1]. One caveat regarding consistency is that if a request is made to a key name before the object is created, Amazon S3 provides eventual consistency for read-after-write [1]. Some sources state that AWS offers read-after-write consistency since December 2020 [7].

## Sources

[1] How does bucket versioning affect S3's read-after-write consistency guarantee?  
    https://stackoverflow.com/questions/40368530/how-does-bucket-versioning-affect-s3s-read-after-write-consistency-guarantee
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
[7] s3fs-fuse/s3fs-fuse  
    https://github.com/s3fs-fuse/s3fs-fuse
[8] tpyo/amazon-s3-php-class  
    https://github.com/tpyo/amazon-s3-php-class

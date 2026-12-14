# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

For newly created objects, S3 supports "read-after-first write" consistency [1].
However, when overwriting an existing object, accessing the object by key alone will yield an eventually consistent result [1].
A caveat exists for new objects: if a HEAD or GET request is made to the key name before the object is created, Amazon S3 provides eventual consistency for read-after-write [1].
AWS has offered read-after-write consistency since December 2020 [5].

## Sources

[1] How does bucket versioning affect S3's read-after-write consistency guarantee?  
    https://stackoverflow.com/questions/40368530/how-does-bucket-versioning-affect-s3s-read-after-write-consistency-guarantee
[2] An Evaluation of Amazon's Grid Computing Services: EC2, S3, and SQS  
    http://nrs.harvard.edu/urn-3:HUL.InstRepos:24829568
[3] yashsheth46/MobileCloudCache  
    https://github.com/yashsheth46/MobileCloudCache
[4] Using Lightweight Formal Methods to Validate a Key-Value Storage Node in Amazon S3  
    https://doi.org/10.1145/3477132.3483540
[5] s3fs-fuse/s3fs-fuse  
    https://github.com/s3fs-fuse/s3fs-fuse
[6] Optimizing ETL and ELT Processes in a Web Application with Amazon S3 and Athena Architecture  
    https://nbn-resolving.org/urn:nbn:de:hbz:6-11928558315
[7] tpyo/amazon-s3-php-class  
    https://github.com/tpyo/amazon-s3-php-class
[8] SFTP Proxy pro AWS S3  
    http://hdl.handle.net/10467/90006

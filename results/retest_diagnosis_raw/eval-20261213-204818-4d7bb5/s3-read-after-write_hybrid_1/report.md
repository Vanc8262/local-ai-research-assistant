# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

### Current Amazon S3 Guarantee
Today, Amazon S3 provides **strong read-after-write consistency** automatically for *all* applications and storage requests across all AWS regions, at no additional cost and without sacrificing performance or regional isolation [3, 4, 5, 11].

Specifically, after a successful write operation—whether it is uploading a brand-new object, overwriting an existing object, deleting an object, or modifying object tags, ACLs, and metadata—any subsequent `GET` or `LIST` request is guaranteed to immediately return the latest version or reflect the precise changes [1, 3, 5, 11]. For example, if you overwrite an object and immediately read it, S3 will always return the new version rather than stale data [2, 11]. Likewise, deleting an object means it will immediately disappear from bucket listings [2].

### How It Changed
This represents a major shift from S3's legacy behavior:
* **Before December 2020:** S3 used an **eventual consistency** model for overwrite `PUT`s and `DELETE`s, while new object `PUT`s generally offered read-after-write consistency [2, 10]. Because of this eventual consistency, reading an object right after overwriting or deleting it could briefly return stale data or the old version, which frequently caught developers off guard [1, 2]. To work around this, developers often had to implement custom retry-and-wait logic (such as artificial sleep timers) or rely on auxiliary tools and databases like Amazon DynamoDB, EMRFS Consistent View, or S3Guard for big data workloads [1, 2, 3, 5].
* **Since December 2020:** S3 upgraded all GET, PUT, DELETE, and LIST operations to be strongly consistent by default [1, 5]. This structural change eliminated the need for artificial sleep hacks, retry loops, and auxiliary consistency layers (like S3Guard or EMRFS Consistent View) [1, 2, 5].

## Sources

[1] S3 Consistency Model Explained: What Changed From Eventual to Strong | Priodemy  
    https://priodemy.com/blog/s3-consistency-model-explained
[2] AWS S3 now provides strong read-after-write consistency — TIL | Ratn Labs | Ratn Labs  
    https://blog.ratnesh-maurya.com/til/aws-s3-eventual-consistency
[3] Amazon S3 now delivers strong read-after-write consistency automatically for all applications  
    https://www.amazonaws.cn/en/new/2020/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications
[4] Amazon S3 now delivers strong read-after-write consistency automatically for all applications - AWS  
    https://aws.amazon.com/about-aws/whats-new/2020/12/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications
[5] Amazon S3 Update – Strong Read-After-Write Consistency | AWS News Blog  
    https://aws.amazon.com/blogs/aws/amazon-s3-update-strong-read-after-write-consistency
[6] Amazon S3 Update – Strong Read-After-Write Consistency | AWS News Blog  
    https://aws.amazon.com/jp/blogs/aws/amazon-s3-update-strong-read-after-write-consistency
[7] Amazon S3 Now Delivers Strong Read-After-Write Consistency - InfoQ  
    https://www.infoq.com/news/2020/12/aws-s3-strong-consistency
[8] Amazon S3 現在變成 Strong Read-After-Write Consistency 啦… – Gea-Suan Lin's BLOG  
    https://blog.gslin.org/archives/2020/12/02/9852/amazon-s3-%E7%8F%BE%E5%9C%A8%E8%AE%8A%E6%88%90-strong-read-after-write-consistency-%E5%95%A6
[10] What does read-after-write consistency really mean on new object PUT in S3? | Codemia  
    https://codemia.io/knowledge-hub/path/what_does_read-after-write_consistency_really_mean_on_new_object_put_in_s3
[11] S3 Data Consistency Model | Rendy Eka Saputra (RES)  
    https://res.id.au/docs/developer-associate/section-13-advanced-s3/s3-data-consistency-model
[12] S3 Consistency Model Explained – Strong Read-After-Write [2026]  
    https://jayendrapatil.com/aws-s3-data-consistency-model
[13] Amazon S3 Now Delivers Strong Read-After-Write Consistency - InfoQ  
    https://www.infoq.com/news/2020/12/aws-s3-strong-consistency

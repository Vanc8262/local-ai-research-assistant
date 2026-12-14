# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

Today, Amazon S3 provides automatic **strong read-after-write consistency** for all object operations (including PUTs for new objects, overwrite PUTs, DELETEs, and LIST operations) across all AWS regions, storage classes, and at no additional cost [1, 2, 7, 13]. This guarantees that after a successful write operation completes, any subsequent read or list request will immediately and reliably return the latest version of the object or bucket state without any propagation delay, lag, or risk of returning stale data [1, 4, 12].

### How it Changed
This represents a major shift from how Amazon S3 operated prior to **December 1, 2020** [1, 5, 11].

* **Before December 2020:** S3 relied on an eventual consistency model for overwrite PUTs and DELETEs [2, 5, 13]. While brand-new object PUTs were generally read-after-write consistent (with minor caveats), overwriting an existing object or deleting it meant that a subsequent read could briefly return stale data or the old version, and list operations might not immediately reflect the changes [1, 5, 12]. Because of this, developers frequently had to implement complex workarounds—such as artificial sleep timers, retry loops, and read-your-own-write logic—to handle race conditions caused by replication lag [3, 5, 8, 9].
* **Since December 1, 2020:** AWS updated S3 to deliver strong consistency natively and automatically for all applications without impacting performance, availability, or requiring any configuration changes [1, 11, 12, 13]. This update effectively eliminated an entire category of race-condition bugs and allowed developers to safely strip out legacy retry-and-wait hacks from their codebases [1, 3, 8, 9].

However, critical analysis of the model notes that while object operations are strongly consistent, certain metadata elements—such as bucket-level settings (bucket creation, deletion, or versioning configurations) and Cross-Region Replication—maintain eventual or asynchronous behavior by design [5]. Furthermore, strong consistency within S3 does not turn the object store into a transactional database [1].

## Sources

[1] S3 Consistency Model Explained: What Changed From Eventual to Strong | Priodemy  
    https://priodemy.com/blog/s3-consistency-model-explained
[2] AWS S3 now provides strong read-after-write consistency — TIL | Ratn Labs | Ratn Labs  
    https://blog.ratnesh-maurya.com/til/aws-s3-eventual-consistency
[3] Amazon S3 Interview Questions · Tarmac  
    https://gettarmac.com/interview-questions/aws-s3-interview-questions
[4] Amazon S3 Guide: Storage Classes and Pricing | Signisys  
    https://www.signisys.com/blog/amazon-s3-the-definitive-guide-to-aws-object-storage
[5] What is eventual consistency - the S3 promise, honestly  
    https://www.logeshwaran.org/2026/09/aws-s3-eventual-consistency-explained.html
[6] Strong vs Eventual Consistency 2026  
    https://www.starwindsoftware.com/blog/strong-vs-eventual-consistency
[7] S3 Data Consistency Model: Strong Read-After-Write (2026) | ADHDecode  
    https://adhdecode.com/articles/s3/s3-data-consistency-model
[8] S3 Consistency Model Explained: What Changed From Eventual to Strong | Priodemy  
    https://priodemy.com/blog/s3-consistency-model-explained
[9] AWS S3 now provides strong read-after-write consistency — TIL | Ratn Labs | Ratn Labs  
    https://blog.ratnesh-maurya.com/til/aws-s3-eventual-consistency
[10] Top 40+ Asked AWS S3 Interview Questions and Answers | Updated 2026  
    https://www.acte.in/aws-s3-interview-questions-and-answers
[11] Amazon S3 consistency model — Open Lakehouse Wiki  
    https://wiki.openlakehouse.io/wiki/Amazon_S3_consistency_model
[12] Amazon S3 now delivers strong read-after-write consistency automatically for all applications  
    https://www.amazonaws.cn/en/new/2020/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications
[13] Amazon S3 Now Delivers Strong Read-After-Write Consistency - InfoQ  
    https://www.infoq.com/news/2020/12/aws-s3-strong-consistency
[14] Introducing strong consistency for Amazon S3  
    https://www.youtube.com/watch?v=X2IJ0hhHb3I&xstg=CAMSBhUDze3xHw%3D%3D
[15] Amazon S3 now delivers strong read-after-write consistency automatically for all applications - AWS  
    https://aws.amazon.com/about-aws/whats-new/2020/12/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications

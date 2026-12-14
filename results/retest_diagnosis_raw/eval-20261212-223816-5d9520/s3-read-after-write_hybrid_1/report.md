# What guarantee does Amazon S3 give today about reading an object right after it is written or overwritten, and how did that change?

**Current Guarantee Provided by Amazon S3**
Today, Amazon S3 provides automatic **strong read-after-write consistency** for all object operations—including `PUT` (both brand-new uploads and overwrites), `DELETE`, `GET`, `LIST`, and operations on object metadata, tags, and ACLs [1, 2, 4, 7]. This guarantee applies globally to all AWS Regions and buckets at no additional cost and without requiring any configuration changes [2][4][8][9][10].

Consequently, once a write or delete operation is successfully acknowledged, any subsequent read or list request executed immediately afterward is guaranteed to return the latest version of the object or accurately reflect the added or deleted keys [1, 3, 4, 5, 10]. However, certain bucket-level settings (such as bucket creation, deletion, or versioning configurations) and cross-region replication remain eventually consistent or asynchronous [6].

**How and When It Changed**
* **Before December 1, 2020:** S3 operated under an eventual consistency model for overwrite `PUT`s and `DELETE`s [3, 6]. While brand-new object `PUT`s were generally read-after-write consistent (with minor caveats), overwriting an existing object or deleting one meant that immediate subsequent reads could briefly return stale or older versions of the data until the updates propagated [1, 3, 6]. This model forced developers to build workarounds, such as retry logic or custom tracking mechanisms, to handle race conditions [2, 3].
* **On December 1, 2020:** AWS updated S3 to deliver strong read-after-write consistency automatically for all applications across all regions [1, 5, 8, 9]. This transition eliminated the legacy eventual consistency behavior for object updates and removals without impacting system performance or availability, effectively removing a major class of application race-condition bugs [1, 2].

## Sources

[1] S3 Consistency Model Explained: What Changed From Eventual to Strong | Priodemy  
    https://priodemy.com/blog/s3-consistency-model-explained
[2] Amazon S3 Interview Questions · Tarmac  
    https://gettarmac.com/interview-questions/aws-s3-interview-questions
[3] AWS S3 now provides strong read-after-write consistency — TIL | Ratn Labs | Ratn Labs  
    https://blog.ratnesh-maurya.com/til/aws-s3-eventual-consistency
[4] S3 Data Consistency Model: Strong Read-After-Write (2026) | ADHDecode  
    https://adhdecode.com/articles/s3/s3-data-consistency-model
[5] Amazon S3 now delivers strong read-after-write consistency automatically for all applications  
    https://www.amazonaws.cn/en/new/2020/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications
[6] What is eventual consistency - the S3 promise, honestly  
    https://www.logeshwaran.org/2026/09/aws-s3-eventual-consistency-explained.html
[7] SL#114 - AWS Services (11/120) - Amazon S3: Strong Consistency, Eleven Nines, and the Request Bill Nobody Models  
    https://www.softwareletters.com/p/sl-114-aws-services-11-120-amazon-s3-strong-consistency-eleven-nines-and-the-request-bill-nobody-mod
[8] Amazon S3 consistency model — Open Lakehouse Wiki  
    https://wiki.openlakehouse.io/wiki/Amazon_S3_consistency_model
[9] S3 Eventual Consistency vs Strong Consistency Explained | AIOZ Network | AIOZ Blog  
    https://aiozstorage.network/knowledge-hub/detail/eventual-vs-strong-consistency-s3
[10] S3 Data Consistency Model | Rendy Eka Saputra (RES)  
    https://res.id.au/docs/developer-associate/section-13-advanced-s3/s3-data-consistency-model

# What does the CAP theorem say about distributed data stores?

The CAP theorem states that a distributed data store can provide at most two of three desired guarantees simultaneously: Consistency, Availability, and Partition Tolerance [3]. When a network partition occurs, preventing nodes from communicating, the system faces a trade-off between providing Consistency and Availability, meaning it cannot guarantee both at the same time [2]. Specifically, the theorem asserts that during a network partition, a distributed system must choose to either maintain strong Consistency or maintain Availability, but not both [5]. Consistency means that all nodes return the same, most recent, and successful write for every client [2]. Availability means that every request receives a non-error response, though it may not contain the most recent write [9]. Partition Tolerance refers to the system's ability to continue functioning despite network failures that prevent nodes from exchanging messages [5]. Because network partitions are a fact of life in distributed systems, the practical implication is that architects must prioritize either Consistency or Availability when communication is disrupted [2]. Some systems, known as CP systems, sacrifice Availability by returning errors or blocking requests to ensure no client reads inconsistent data [9]. Other systems, known as AP systems, sacrifice Consistency by returning locally available (potentially stale) data to ensure the service remains responsive [7]. The theorem was first advanced by Professor Eric A [3]. Brewer in 2000 and later formally proven by Seth Gilbert and Nancy Lynch [3]. The core logic dictates that if a node cannot confirm a write with its peers due to a partition, it must either reject the request (sacrificing Availability) or accept it and risk inconsistency (sacrificing Consistency) [10]. Real-world examples include Apache Cassandra, which defaults to an AP model by delivering availability and partition tolerance but not always consistency [3]. Conversely, systems like ZooKeeper and etcd are structured as CP by default, refusing to serve potentially stale reads or commit writes during a partition [12]. It is important to note that a system labeled "CA" (Consistent and Available) essentially assumes no partitions occur, which is practically equivalent to a single-node database rather than a true distributed system [8]. Therefore, in any genuine distributed environment where partitions are possible, the choice effectively reduces to a binary decision between CP and AP behaviors [9].

## Sources

[1] CAP Theorem  
    http://influxdata.com/glossary/cap-theorem/
[2] The CAP Theorem in DBMS - GeeksforGeeks  
    https://www.geeksforgeeks.org/dbms/the-cap-theorem-in-dbms/
[3] What Is the CAP Theorem? | IBM  
    https://www.ibm.com/topics/cap-theorem
[4] CAP theorem - Wikipedia  
    https://en.wikipedia.org/wiki/CAP_theorem
[5] CAP Theorem in System Design - GeeksforGeeks  
    https://www.geeksforgeeks.org/system-design/cap-theorem-in-system-design/
[6] What is the CAP theorem and what trade-offs does it imply for distributed databases?  
    https://www.designgurus.io/answers/detail/what-is-the-cap-theorem-and-what-trade-offs-does-it-imply-for-distributed-databases
[7] CAP Theorem: Consistency, Availability, and Partition Tolerance Explained  
    https://distributedsystemauthority.com/cap-theorem
[8] CAP Theorem Explained: Database Trade-Offs (2026) | TechPlained  
    https://www.techplained.com/cap-theorem
[9] CAP Theorem and Distributed Systems (Trade-offs of Consistency, Availability, and Partition Tolerance)  
    https://kenji.blog/en/p/cap-theorem-distributed-systems-tradeoff
[10] Understanding the CAP Theorem | Grasp  
    https://paths.grasp.study/modules/d7ae6702-f752-4afd-bd6b-92505e04c8dc/lessons/4ed76913-034b-43c4-87ca-15b5a63740f3
[11] CAP and PACELC: The Tradeoff That Keeps Confusing People - The HLD Handbook  
    https://hld.handbook.academy/curriculum/distributed-systems-theory/cap-and-pacelc
[12] Understanding CAP Theorem Tradeoffs in Practice - DevX  
    https://www.devx.com/uncategorized/understanding-cap-theorem-tradeoffs-in-practice
[13] The CAP Theorem — Databases · Fermi  
    https://fermi.ai/wiki/cs-db-cap-theorem
[14] CAP Theorem in Practice: Consistency Tradeoffs Explained — CODERCOPS  
    https://blog.codercops.com/blog/cap-theorem-consistency-tradeoffs-practice-2026
[15] CAP Theorem — Consistency, Availability, Partition Tolerance | Unseel  
    https://unseel.com/cs/cap-theorem
[16] CAP Theorem vs PACELC: Understanding Distributed System Trade-offs  
    https://www.designgurus.io/blog/system-design-interview-basics-cap-vs-pacelc
[17] The CAP Theorem — Databases · Fermi  
    https://fermi.ai/wiki/cs-db-cap-theorem
[18] Consistency Models and the CAP Theorem — Sujeet Jaiswal - Principal Software Engineer  
    https://sujeet.pro/articles/consistency-and-cap-theorem
[19] Day 20: The CAP Theorem is Lie? Master PACELC & Distributed Consistency | System Design Masterclass  
    https://www.youtube.com/watch?v=K-2Rj31Tqjo

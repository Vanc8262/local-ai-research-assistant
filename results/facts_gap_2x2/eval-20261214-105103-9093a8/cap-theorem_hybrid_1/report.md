# What does the CAP theorem say about distributed data stores?

The CAP theorem states that a distributed data store or networked shared-data system can guarantee at most two of the following three properties simultaneously: Consistency, Availability, and Partition Tolerance [1], [3], [4], [9]. Proposed by Eric Brewer in 2000 and formally proven by Seth Gilbert and Nancy Lynch in 2002, it serves as a foundational trade-off model for distributed database and system design [1], [2], [3], [4].

The three core properties are defined as follows:
* **Consistency (C):** Every read operation receives either the most recent write or an error, meaning all nodes display the same data simultaneously (often referred to as linearizability) [1], [3], [4].
* **Availability (A):** Every non-failing node receives a non-error response to every request, though that response is not guaranteed to reflect the most recent write (it may be stale) [1], [2], [4], [8], [9].
* **Partition Tolerance (P):** The system continues to operate despite an arbitrary number of messages being dropped, delayed, or failing due to network breaks between nodes [1], [2], [3], [4].

**Critical Nuance and Real-World Trade-offs:**
While the theorem is often described as choosing "two out of three," critical analyses of distributed systems note that network partitions are a physical reality rather than an optional design choice [5], [8], [12]. Because network failures and packet drops cannot be entirely prevented in distributed environments, partition tolerance ($P$) is mandatory [5], [8], [12].

Consequently, when a network partition actually splits a distributed data store, system designers are forced to make an explicit trade-off between the remaining two properties [2], [4], [5], [8]:
1. **CP Systems (Consistency + Partition Tolerance):** The system prioritizes data correctness and consistency over availability [3], [4], [8]. If a partition occurs, non-leader or disconnected nodes may return errors or refuse to serve requests to prevent exposing stale or conflicting data (e.g., Apache ZooKeeper, etcd, HBase) [3], [10], [11].
2. **AP Systems (Availability + Partition Tolerance):** The system prioritizes continuous availability over immediate consistency [8], [10]. During a partition, working nodes will respond to requests with whatever data they currently hold, which may be stale, and reconcile the data inconsistencies once the network heals (e.g., Apache Cassandra, DynamoDB) [8], [10].

Traditional single-node or relational databases that do not cross network boundaries can theoretically achieve CA, but once a database is distributed across a network, CA ceases to be a viable architectural model during network failures [6], [10], [14].

## Sources

[1] CAP Theorem — SystemDesign  
    https://systemdesign.ops4life.com/guides/cap-theorem
[2] CAP Theorem — System Design Notes | Rabinarayan Patra  
    https://www.rabinarayanpatra.com/system-design/cap-theorem
[3] CAP Theorem Explained: Consistency, Availability, Partition | Inference Systems  
    https://inferensys.com/glossary/multi-agent-system-orchestration/consensus-mechanisms-for-ai/cap-theorem
[4] CAP Theorem: Definition, Trade-offs, and Distributed Systems | Inference Systems  
    https://inferensys.com/glossary/multi-agent-system-orchestration/conflict-resolution-algorithms/cap-theorem
[5] CAP Theorem: Consistency, Availability, Partition Tolerance | Inference Systems  
    https://inferensys.com/glossary/agentic-cognitive-architectures/self-consistency-mechanisms/cap-theorem
[6] What is CAP Theorem in Distributed Systems with Example  
    https://www.c-sharpcorner.com/article/what-is-cap-theorem-in-distributed-systems-with-example
[7] CAP Theorem 101: Balancing Consistency, Availability & Partition Tolerance - DEV Community  
    https://dev.to/manas_tole_039/cap-theorem-101-balancing-consistency-availability-partition-tolerance-2c7f
[8] CAP Theorem: Consistency, Availability, Partition Tolerance | Inference Systems  
    https://inferensys.com/glossary/multi-agent-system-orchestration/state-synchronization/cap-theorem
[9] CAP Theorem in System Design: Consistency, Availability, and Partition Tolerance — quyennv.com  
    https://quyennv.com/blog/cap-theorem-in-system-design
[10] CAP Theorem — System Design Notes | Rabinarayan Patra  
    https://www.rabinarayanpatra.com/system-design/cap-theorem
[11] CAP Theorem and Distributed Data Stores | Grasp  
    https://grasp.study/courses/6481dadd-8fca-4e9c-8d8d-91834a629c4d/modules/aeb6a107-ae80-40e5-bb34-0f3e4baf9340/lessons/6e40bed2-7e32-466c-a9af-e758d12a5241
[12] CAP theorem - Wikipedia  
    https://en.wikipedia.org/wiki/CAP_theorem#bodyContent
[13] CAP Theorem and Caching in System Design Simplified 2026 | Distributed System | Scaler  
    https://www.youtube.com/watch?v=mJ_JZCKTki8
[14] What is the CAP Theorem? | Data Basecamp  
    https://databasecamp.de/en/data/cap-theorem-en

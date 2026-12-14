# What does the CAP theorem say about distributed data stores?

The CAP theorem states that any distributed data store can provide at most two of the following three guarantees simultaneously: consistency, availability, and partition tolerance [1]. Specifically, it is impossible for a distributed data store to simultaneously provide more than two of these three guarantees [2]. In the presence of a network partition, where messages are dropped or delayed between nodes, a system must choose between preserving consistency or availability, but not both [1]. During a network partition, the system must choose between returning potentially stale data (which maintains availability but sacrifices consistency) or refusing to respond (which maintains consistency but sacrifices availability) [10]. For example, if a system prioritizes consistency and partition tolerance (CP), it will refuse to serve requests that it cannot guarantee are consistent, effectively sacrificing availability during a partition [2]. Conversely, if a system prioritizes availability and partition tolerance (AP), it will remain available despite partitions but cannot guarantee that all nodes have the latest data, thus sacrificing immediate consistency [6]. The theorem asserts that no distributed system is safe from network failures, thus network partitioning generally has to be tolerated, leaving designers with the choice between consistency or availability [15]. While some systems like single-node databases can provide both consistency and availability, this combination is theoretically impossible in a distributed setting where partitions occur [8]. Therefore, the core statement of the CAP theorem is that a distributed system cannot simultaneously guarantee full consistency, full availability, and full partition tolerance in the event of network failures or communication outages [19].

## Sources

[1] CAP Theorem — System Design Notes | Rabinarayan Patra  
    https://www.rabinarayanpatra.com/system-design/cap-theorem
[2] CAP Theorem and Distributed Data Stores | Grasp  
    https://grasp.study/courses/6481dadd-8fca-4e9c-8d8d-91834a629c4d/modules/aeb6a107-ae80-40e5-bb34-0f3e4baf9340/lessons/6e40bed2-7e32-466c-a9af-e758d12a5241
[3] CAP theorem - Wikipedia  
    https://en.wikipedia.org/wiki/CAP_theorem#bodyContent
[4] CAP Theorem and Caching in System Design Simplified 2026 | Distributed System | Scaler  
    https://www.youtube.com/watch?v=mJ_JZCKTki8
[5] What Is the CAP Theorem? | Redisson  
    https://redisson.pro/glossary/cap-theorem.html
[6] https://www.designgurus.io/course-play/grokking-database-fundamentals-for-tech-interviews/doc/the-cap-theorem-and-its-implications  
    https://www.designgurus.io/course-play/grokking-database-fundamentals-for-tech-interviews/doc/the-cap-theorem-and-its-implications
[7] CAP Theorem in System Design: Consistency, Availability, and Partition Tolerance — quyennv.com  
    https://quyennv.com/blog/cap-theorem-in-system-design
[8] CAP Theorem 101: Balancing Consistency, Availability & Partition Tolerance - DEV Community  
    https://dev.to/manas_tole_039/cap-theorem-101-balancing-consistency-availability-partition-tolerance-2c7f
[9] I am Raghuveer | CAP Theorem Explained  
    https://www.iamraghuveer.com/posts/cap-theorem
[10] Understanding the CAP Theorem: Consistency, Availability, and Partition Tolerance in System Design  
    https://www.freecodecamp.org/news/understanding-the-cap-theorem-consistency-availability-and-partition-tolerance-in-system-design
[11] GitHub - Devinterview-io/cap-theorem-interview-questions: 🟣 Cap Theorem interview questions and answers to help you prepare for your next software architecture and design patterns interview in 2026. · GitHub  
    https://github.com/Devinterview-io/cap-theorem-interview-questions
[12] The CAP Theorem Explained: Trade-offs in Distributed Systems  
    https://www.thecoder.cafe/p/cap
[13] CAP Theorem : The Heart of Distributed Systems  
    https://devarchdigest.substack.com/p/cap-theorem-the-heart-of-distributed
[14] CAP Theorem: Comprehensive Guide to Consistency, Availability, and Partition Tolerance | Robina Li  
    https://robinali34.github.io/blog_system_design/2025/11/29/cap-theorem-guide
[15] CAP theorem  
    https://en.wikipedia.org/wiki/CAP_theorem
[16] The CAP Theorem: The Backbone of Distributed Systems  
    https://newsletter.enginuity.software/p/the-cap-theorem-in-distributed-systems
[17] Principles Of The CAP Theorem And Distributed Data  
    https://www.linuxfoundation.org/webinars/principles-of-the-cap-theorem-and-distributed-data
[18] CAP theorem - Availability and Beyond: Understanding and Improving the Resilience of Distributed Systems on AWS  
    https://docs.aws.amazon.com/whitepapers/latest/availability-and-beyond-improving-resilience/cap-theorem.html
[19] Evidi | The CAP Theorem  
    https://www.evidi.com/techdictionary/cap-teoremet
[20] Medium  
    https://medium.com/@kiranpuli/the-cap-theorem-understanding-the-trade-offs-in-distributed-systems-6d39fb871fc9
[21] Medium  
    https://medium.com/@ngneha090/understanding-the-cap-theorem-balancing-consistency-availability-and-partition-cb11c2b97e2b
[22] CAP theorem ? · recodehive · Discussion #905 · GitHub  
    https://github.com/orgs/recodehive/discussions/905
[23] The Mirage of CAP Theorem | Space and Time  
    https://spaceandtime.io/blog/the-mirage-of-cap-theorem
[24] What is the CAP Theorem? | Data Basecamp  
    https://databasecamp.de/en/data/cap-theorem-en
[25] Understanding CAP Theorem in Distributed Systems  
    https://devopsideas.com/understanding-cap-theorem-in-distributed-systems
[26] CAP or no CAP? Understanding when the CAP theorem applies and what it means. | DeBrie Advisory  
    https://alexdebrie.com/posts/when-does-cap-theorem-apply
[27] CAP Theorem of the distributed system  
    https://ducmanhphan.github.io/2020-02-01-CAP-Theorem-of-the-distributed-system
[28] Mastering the CAP Theorem: Insights for Distributed Systems | MongoDB  
    https://www.mongodb.com/resources/basics/databases/cap-theorem

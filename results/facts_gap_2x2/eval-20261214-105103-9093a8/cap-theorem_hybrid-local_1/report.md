# What does the CAP theorem say about distributed data stores?

According to the CAP theorem, a distributed system (a network storing data across multiple physical or virtual nodes) can only deliver on two of three desired characteristics simultaneously: **Consistency (C), Availability (A), and Partition tolerance (P)** [1].

The three core characteristics are defined as follows:
* **Consistency:** Every node in the system reflects the most recent write to any part of the system [5], meaning all nodes see the same data at the same time. *(Note: This is distinct from the consistency guaranteed in traditional ACID database transactions) [3].*
* **Availability:** Every non-failing node must return a response to every received request, though it is not guaranteed to contain the most recent version of the data [3]. *(Note: This definition differs from high availability in software architecture) [3].*
* **Partition tolerance:** The system continues to operate despite an arbitrary number of message drops or delays (network partitions) occurring between nodes [3].

### Critical Nuances and Modern Interpretations

* **The "Two-Out-Of-Three" Misconception:** While the theorem is often summarized as "pick two" out of consistency, availability, and partition tolerance, system creator Eric Brewer noted that this framing can be somewhat misleading [3]. Network partitions are an inevitable reality in distributed networks rather than a feature a designer can simply "choose" not to have [3][5]. Therefore, the theorem fundamentally dictates that **in the presence of a network partition (P), designers must trade off between consistency (C) and availability (A)** [3, 5]. When there are no partitions, systems can achieve both high consistency and availability [3].
* **Database Classification (CP vs. AP):** NoSQL and distributed databases are often classified based on which of these trade-offs they prioritize during network partitions [1]:
  * **CP Databases:** Deliver consistency and partition tolerance at the expense of availability [1]. If a partition occurs, the system will make non-consistent nodes unavailable until the partition is resolved [1]. Traditional RDBMS and some NoSQL systems (such as MongoDB and Redis) prioritize consistency [4].
  * **AP Databases:** Deliver availability and partition tolerance at the expense of strict consistency [1]. Systems like Apache Cassandra, CouchDB, and Riak ensure availability and performance during partitions, relying instead on eventual consistency [2, 4, 5].
* **Modern System Flexibilities:** Many modern distributed databases offer flexible configuration options allowing users to tune consistency and availability levels depending on specific application requirements [4, 5]. Furthermore, advances in partition recovery techniques and infrastructure (such as worldwide private fiber networks and GPS clock synchronization used by cloud services like Google Spanner) help minimize the frequency and impact of network partitions [3, 4, 5].

## Sources

[1] What Is the CAP Theorem? | IBM  
    https://www.ibm.com/think/topics/cap-theorem
[2] The CAP theorem is a very strong limit on providing both availab…  
    http://news.ycombinator.com/item?id=859704
[3] CAP theorem  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/CAP_theorem
[4] CAP theorem  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/CAP_theorem
[5] Devinterview-io/cap-theorem-interview-questions  
    https://github.com/Devinterview-io/cap-theorem-interview-questions
[6] aksinghdce/CAP-Theorem  
    https://github.com/aksinghdce/CAP-Theorem
[7] markjbrown/cosmos-global-distribution-demos  
    https://github.com/markjbrown/cosmos-global-distribution-demos
[8] moguchev/CAP-PACELC-DEMO  
    https://github.com/moguchev/CAP-PACELC-DEMO
[9] substratum-labs/harmonia  
    https://github.com/substratum-labs/harmonia

# What does the CAP theorem say about distributed data stores?

Source [1] describes a GitHub repository containing benchmarks intended to demonstrate the CAP/PACELC theorem but does not state the theorem's definition itself. Source [2] explains that understanding the CAP theorem is foundational for designing distributed systems and that while achieving all three attributes (Consistency, Availability, Partition Tolerance) is often called the "Holy Grail," in practice a system must prioritize two attributes to streamline potential issues. This source further states that the theorem suggests that in the presence of a network partition, a choice has to be made between availability and consistency [2]. Regarding specific implementations, Source [2] mentions that Cassandra and Riak are favored for their AP potential in settings where availability and partition tolerance are crucial. Conversely, it states that Google's Spanner balances strong consistency and low latency but operates without network partitions, and Amazon's DynamoDB ensures availability and performance at the expense of strong consistency [2]. Source [2] also defines consistency in this context as the requirement that all nodes in the system reflect the most recent write to any part of the system. Finally, Source [2] identifies eventual consistency as a model where updates made to the system will propagate and reach all nodes eventually. Source [3] discusses environmental offset protocols and auctions and contains no information regarding the CAP theorem or distributed data stores.

## Sources

[1] markjbrown/cosmos-global-distribution-demos  
    https://github.com/markjbrown/cosmos-global-distribution-demos
[2] Devinterview-io/cap-theorem-interview-questions  
    https://github.com/Devinterview-io/cap-theorem-interview-questions
[3] Cap-and-Invest (Washington state)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Cap-and-Invest_(Washington_state)

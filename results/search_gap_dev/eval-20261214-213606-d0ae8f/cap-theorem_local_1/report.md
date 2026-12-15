# What does the CAP theorem say about distributed data stores?

The CAP theorem states that a distributed system can deliver on only two of three desired characteristics: consistency, availability, and partition tolerance [1]. It explains that when a network partition occurs, a distributed system can provide either consistency or availability, but not both simultaneously [2]. The theorem asserts that no distributed system is safe from network failures, thus network partitioning generally has to be tolerated [4]. When a network partition failure happens, the system must decide whether to cancel the operation to ensure consistency or proceed with the operation to provide availability, though this risks inconsistency [4]. If consistency is chosen over availability, the system will return an error or a timeout if particular information cannot be guaranteed to be up to date due to network partitioning [4]. Conversely, if availability is chosen, every request received by a non-failing node in the system must result in a response, without the guarantee that it contains the most recent version of the data [4]. The theorem applies similar logic to distributed systems where one must pick two out of the three options, much like picking two out of "Cheap, Fast, and Good" [3]. Because partitions cannot be avoided in practical distributed systems, a system delivering both consistency and availability (CA) effectively cannot exist in a truly distributed environment [5]. Therefore, the CAP theorem represents a very strong limit on providing both availability and consistency in any distributed system [7]. In practice, this means that during a network partition, a CP system stops serving requests it cannot answer consistently, causing clients on the minority side to get errors while the data stays correct [9]. An AP system, however, continues to operate despite arbitrary numbers of messages being dropped or delayed, ensuring availability but potentially returning stale data [4].

## Sources

[1] CAP Theorem  
    http://influxdata.com/glossary/cap-theorem/
[2] The CAP Theorem in DBMS - GeeksforGeeks  
    https://www.geeksforgeeks.org/dbms/the-cap-theorem-in-dbms/
[3] What Is the CAP Theorem? | IBM  
    https://www.ibm.com/topics/cap-theorem
[4] CAP theorem  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/CAP_theorem
[5] What Is the CAP Theorem? | IBM  
    https://www.ibm.com/topics/cap-theorem
[6] CAP theorem - Wikipedia  
    https://en.wikipedia.org/wiki/CAP_theorem
[7] The CAP theorem is a very strong limit on providing both availab…  
    http://news.ycombinator.com/item?id=859704
[8] CAP Theorem Explained with Real Examples - Techoral  
    https://techoral.com/systemdesign/cap-theorem-explained.html
[9] CAP Theorem Explained: The Complete Guide (2026)  
    https://vickybytes.com/blog/cap-theorem-explained

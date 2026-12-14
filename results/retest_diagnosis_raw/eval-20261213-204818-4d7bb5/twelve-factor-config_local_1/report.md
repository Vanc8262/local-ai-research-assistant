# What does the Twelve-Factor App methodology say about where configuration lives and how backing services are treated, and who wrote it?

The Twelve-Factor App methodology states that configuration should be stored in the environment rather than in the codebase [1]. It also treats all backing services, such as data stores and message queues, as attached resources that can be detached by the execution environment [1]. Additionally, the methodology dictates that applications should be deployed as one or more stateless processes with persisted data stored on a backing service [1]. Regarding authorship, the provided sources describe the methodology but do not explicitly name the specific individuals who wrote the original Twelve-Factor App guidelines [2][4]. Some sources note that the twelve factors are cited as a baseline from which developers can adapt or extend their own architectures [1]. Another source indicates that Spring Boot frameworks can help create applications that are twelve-factor compliant [2]. Finally, some critiques suggest that the relevance of the concept might be specific to Heroku while others propose alternative architectures [1].

## Sources

[1] Twelve-Factor App methodology  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Twelve-Factor_App_methodology
[2] Twelve-Factor application pattern with Spring Framework  
    https://ijcseonline.org/index.php/j/article/view/1124
[3] heroku-examples/java-spring-12factor  
    https://github.com/heroku-examples/java-spring-12factor
[4] hmagph/sample.microservices.12factorapp  
    https://github.com/hmagph/sample.microservices.12factorapp
[5] Pope Stephen VI  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Pope_Stephen_VI
[6] Your Disease Risk  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Your_Disease_Risk
[7] Factors affecting Agile adoption: An industry research study of the mobile app sector in Saudi Arabia  
    https://doi.org/10.1016/j.jss.2022.111347
[8] HOPE VI  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/HOPE_VI

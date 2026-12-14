# What does the Twelve-Factor App methodology say about where configuration lives and how backing services are treated, and who wrote it?

A twelve-factor app stores configuration in environment variables, which are also shortened to env vars or env [1]. [1] states that every deployment utilizes a different configuration, which is defined either in an envfile or with secrets [1].

Regarding backing services, [4] states that a twelve-factor application treats backing services, such as data stores and message queues, as attached or replaceable resources [4].

The methodology was introduced in 2011 [3]. [2] and [9] cite A. Wiggins, The Twelve-Factor App, Heroku, 2011 as a reference [2], [9].

## Sources

[1] pcrespov/sample-app-settings  
    https://github.com/pcrespov/sample-app-settings
[2] Applying the Twelve-Factor App Methodology to Enterprise Systems  
    https://doi.org/10.5281/zenodo.18184271
[3] A Case Study on Cloud Migration and Improvement of Twelve-Factor App  
    https://www.utupub.fi/handle/11111/14877
[4] hmagph/sample.microservices.12factorapp  
    https://github.com/hmagph/sample.microservices.12factorapp
[5] baliame/gofigure  
    https://github.com/baliame/gofigure
[6] Twelve-Factor application pattern with Spring Framework  
    https://ijcseonline.org/index.php/j/article/view/1124
[7] heroku-examples/java-spring-12factor  
    https://github.com/heroku-examples/java-spring-12factor
[8] Factors affecting Agile adoption: An industry research study of the mobile app sector in Saudi Arabia  
    https://doi.org/10.1016/j.jss.2022.111347

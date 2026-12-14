# What does the Twelve-Factor App methodology say about where configuration lives and how backing services are treated, and who wrote it?

According to the Twelve-Factor App methodology, configuration should be strictly separated from code and stored in the environment (such as environment variables or externalized configuration stores), ensuring that credentials, URLs, and secrets are never hardcoded [2, 3, 5].

Regarding backing services (such as databases, message brokers, caching systems, and email providers), the methodology dictates that they must be treated as "attached resources" [1, 2, 4, 5]. They should be accessed over a network connection via URLs, locators, or credentials stored in the configuration [1, 3, 4]. A key principle of this approach is that an application should be able to switch or swap between local, third-party, or alternative backing services (such as changing from a local database to a remote one, or swapping message queue providers) simply by modifying the configuration, without requiring any changes to the core application code [2, 3, 4, 5, 6].

The Twelve-Factor App methodology originated from Heroku, a cloud application platform, and is associated principally with Heroku co-founder Adam Wiggins along with other contributors [7].

## Sources

[1] What is The Twelve-Factor App Methodology?  
    https://www.deployhq.com/blog/what-is-the-twelve-factor-app-methodology
[2] Medium  
    https://medium.com/@matias.martinez90/the-twelve-factor-app-a-methodology-for-building-cloud-native-applications-98fd84cb346c
[3] Twelve-Factor App Methodology | DreamFactory  
    https://www.dreamfactory.com/resources/whitepapers/implementing-the-twelve-factor-app-methodology
[4] What is Twelve-Factor App Methodology In Web App Development?  
    https://www.decipherzone.com/blog-detail/twelve-factor-app
[5] The 12-Factor App Methodology: Detailed Analysis, Practice, and Implementation Across Technology…  
    https://medium.com/@divagar.haldurai/the-12-factor-app-methodology-detailed-analysis-practice-and-implementation-across-technology-f018b331c8e2
[6] The 12-Factor App Methodology Explained – BMC Software | Blogs  
    https://www.bmc.com/blogs/twelve-factor-app
[7] Methodology: Twelve-Factor App  
    https://umbrex.com/resources/frameworks/technology-frameworks/twelve-factor-app-methodology
[8] Twelve-Factor App Principles for Developers  
    https://blog.rheinwerk-computing.com/twelve-factor-app-principles-for-developers
[9] Backing Services - The Twelve Factor App Methodology - DEV Community  
    https://dev.to/cadienvan/backing-services-the-twelve-factor-app-methodology-5bja
[10] Twelve-Factor App (2026): The 12 Factors Explained for Modern Backends – Encore  
    https://encore.dev/articles/twelve-factor-app

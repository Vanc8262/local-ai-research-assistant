# What does the Twelve-Factor App methodology say about where configuration lives and how backing services are treated, and who wrote it?

According to the Twelve-Factor App methodology, configuration and backing services are handled in specific ways:

* **Where Configuration Lives:** Configuration—such as database credentials, API keys, and external service URLs—should be stored in environment variables (or the "environment") rather than hardcoded into the codebase [1, 2, 4, 6]. Storing configuration in the environment allows the exact same codebase to be deployed across different environments (such as development, staging, and production) without making any code changes, maintaining a strict separation between code and configuration [2].
* **How Backing Services Are Treated:** Backing services (defined as any service the app consumes over a network as part of its normal operation, such as databases, message queues, caching systems, and external storage) must be treated as "attached resources" [1, 2, 8, 9]. The methodology states that the application should make no distinction between local and third-party services; instead, they are accessed via locators or credentials stored in the configuration [5, 9]. Because they are decoupled through configuration, backing services can be swapped out, replaced, or scaled independently (for instance, switching from a local database to a managed one, or changing message queue providers) without requiring any modifications to the application's core source code [2, 3, 6, 7].

**Author:**
The Twelve-Factor App methodology was written by Adam Wiggins and was drawn from his experiences at Heroku [1].

## Sources

[1] What Is the Twelve Factor App? 12 Principles Explained (2026)  
    https://www.articsledge.com/post/twelve-factor-app
[2] 12 Factor App Methodology | Sina Riyahi  
    https://www.linkedin.com/posts/sina-riyahi_12-factor-app-methodology-the-twelve-factor-activity-7312483850402586625-Wk0g
[3] Twelve-Factor App (2026): The 12 Factors Explained for Modern Backends – Encore  
    https://encore.dev/articles/twelve-factor-app
[4] The 12 Factor App - multiversecurriculum  
    https://publish.obsidian.md/multiversecurriculum/Curriculum/Web+Servers/The+12+Factor+App
[5] What is The Twelve-Factor App Methodology?  
    https://www.deployhq.com/blog/what-is-the-twelve-factor-app-methodology
[6] Maximizing Cloud-Native Success with the Twelve-Factor App Methodology 🫡  
    https://blog.omnistrate.com/posts/maximizing-cloud-native-success-with-the-twelve-factor-app-methodology
[7] THE 12-FACTOR APP METHODOLOGY EXPLAINED  
    https://blogs.bmc.com/twelve-factor-app?print-posts=pdf
[8] Twelve-Factor App Methodology | DreamFactory  
    https://www.dreamfactory.com/resources/whitepapers/implementing-the-twelve-factor-app-methodology
[9] Building Scalable Microservices & Cloud-Native Apps with the 12-Factor App Methodology  
    https://www.linkedin.com/pulse/building-scalable-microservices-cloud-native-apps-12-factor-kumar-nackc
[10] The 12-Factor App Methodology Explained – BMC Software | Blogs  
    https://www.bmc.com/blogs/twelve-factor-app

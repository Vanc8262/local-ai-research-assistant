# What does the Twelve-Factor App methodology say about where configuration lives and how backing services are treated, and who wrote it?

### **Author**
The Twelve-Factor App methodology was written by **Adam Wiggins**, drawing from his experiences and application patterns observed on the Heroku platform [1, 2].

### **Where Configuration Lives**
* **Storage in the Environment:** Configuration details that vary between deployments—such as database credentials, API keys, hostnames, and service URLs—should never be hardcoded directly into the application code [3, 4, 12]. Instead, they must be stored in **environment variables** (or externalized configuration stores) and read at runtime [3, 8, 12].
* **Separation of Code and Config:** This practice ensures strict separation between the codebase and configuration, allowing the exact same codebase to be deployed across different environments (development, staging, production) without requiring code modifications [3, 4]. It also enhances security by preventing sensitive data from being checked into version control [4].

### **How Backing Services Are Treated**
* **Attached Resources:** A backing service is defined as any external service the application consumes over a network as part of its normal operation (e.g., databases, message queues, caching systems, email services, and binary asset stores) [4, 6, 8]. The methodology dictates that these must be treated as **attached resources** [1, 4].
* **Interchangeability and Decoupling:** The application should be completely agnostic to how a backing service is attached or which specific provider is used [4]. Connections to backing services should be accessed via URLs or locators stored within the configuration [6, 7, 13].
* **No Code Changes for Swapping:** Because the application relies on configuration rather than hardcoded integrations, services can be swapped out, migrated, or failed over with zero code changes (e.g., switching from a local PostgreSQL database to a managed cloud database, or changing from RabbitMQ to another message broker) [4, 10, 12].

## Sources

[1] What Is the Twelve Factor App? 12 Principles Explained (2026)  
    https://www.articsledge.com/post/twelve-factor-app
[2] Twelve-Factor App Guidelines Remain a Cloud-Native Software Checklist  
    https://pro.edgex.exchange/en-US/news/article/twelve-factor-app-cloud-native-software
[3] 12 Factor App Methodology | Sina Riyahi  
    https://www.linkedin.com/posts/sina-riyahi_12-factor-app-methodology-the-twelve-factor-activity-7312483850402586625-Wk0g
[4] Building Better Cloud-Native Applications: An Introduction to the 12-Factor App Methodology | by Yasemin Karakaş | Medium  
    https://medium.com/@yaseminh.karakas/building-better-cloud-native-applications-an-introduction-to-the-12-factor-app-methodology-48ce13f1d02a
[5] Medium  
    https://medium.com/@matias.martinez90/the-twelve-factor-app-a-methodology-for-building-cloud-native-applications-98fd84cb346c
[6] The 12-Factor App Methodology Explained | Net Solutions  
    https://www.netsolutions.com/insights/12-factor-app-methodology
[7] What is The Twelve-Factor App Methodology?  
    https://www.deployhq.com/blog/what-is-the-twelve-factor-app-methodology
[8] Twelve-Factor App Methodology | DreamFactory  
    https://www.dreamfactory.com/resources/whitepapers/implementing-the-twelve-factor-app-methodology
[9] Maximizing Cloud-Native Success with the Twelve-Factor App Methodology 🫡  
    https://blog.omnistrate.com/posts/maximizing-cloud-native-success-with-the-twelve-factor-app-methodology
[10] THE 12-FACTOR APP METHODOLOGY EXPLAINED  
    https://blogs.bmc.com/twelve-factor-app?print-posts=pdf
[11] Twelve-Factor App (2026): The 12 Factors Explained for Modern Backends – Encore  
    https://encore.dev/articles/twelve-factor-app
[12] The 12-Factor App Methodology: Detailed Analysis, Practice, and Implementation Across Technology…  
    https://medium.com/@divagar.haldurai/the-12-factor-app-methodology-detailed-analysis-practice-and-implementation-across-technology-f018b331c8e2
[13] 12-Factor App Methodology: Cloud-Native Principles Explained  
    https://www.youtube.com/watch?v=R_Zvcz-tRM0

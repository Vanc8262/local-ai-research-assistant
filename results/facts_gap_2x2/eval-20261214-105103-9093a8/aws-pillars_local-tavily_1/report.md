# What are the pillars of the AWS Well-Architected Framework and what does each one cover?

The AWS Well-Architected Framework consists of six pillars: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, and Sustainability [5].

**Operational Excellence** focuses on running and monitoring systems to deliver business value while continually improving supporting processes and procedures [7]. It emphasizes automating changes using Infrastructure as Code (IaC) and automated deployments to minimize human error and maximize efficiency [1]. Best practices include conducting post-incident reviews, maintaining centralized operational metrics and logs, and having runbooks for common tasks [2]. The goal is to make small, reversible changes and to ensure that operations support evolution over time in response to changing business context and customer needs [6].

**Security** prioritizes safeguarding information, systems, and assets by assessing risk and developing mitigation planning strategies [1]. The pillar enforces the principle of least privilege, granting users and services only the necessary access levels, and requires strong identity foundations via centralized mechanisms like IAM [2]. Static credentials must be avoided, and there must be a robust system for tracking, logging, and alerting user access [19].

**Reliability** ensures that a workload performs its intended function correctly and consistently when expected throughout its total lifecycle [2]. Comprehensive disaster recovery and business continuity plans are developed, and mechanisms are implemented to detect and respond to failures automatically [20].

**Performance Efficiency** focuses on using computing, storage, database, and network resources efficiently to meet system requirements and maintain efficiency as demand changes and technologies evolve [7].

Teams analyze and attribute expenditure, match supply and demand, and delete unused resources to avoid unnecessary costs [11]. Decisions consider business value, engineering effort, licensing, support, data transfer, and operational risk [8]. Unit economics, such as cost per transaction or order, are monitored to show how efficiency changes as the business grows [8].

**Sustainability** guides teams in reducing the environmental impact of cloud workloads [8]. Core practices involve measuring and tracking the environmental impact, understanding that direct reduction comes from maximizing resource utilization rather than running underutilized hosts [9]. Teams establish clear sustainability goals and implement strategies to achieve them [5]. The pillar treats sustainability as a full component of the framework rather than an appendix, aiming to reduce resource intensity per useful outcome [14].

## Sources

[1] AWS Well-Architected Framework - 6 Pillars (2026)  
    https://www.netcomlearning.com/blog/aws-well-architected-framework
[2] AWS Well-Architected 2026: The 6 Pillars Explained  
    https://www.factualminds.com/blog/aws-well-architected-framework-6-pillars-explained
[3] AWS Well-Architected Framework: 6 Pillars Explained  
    https://www.globesign.com/blog/aws-well-architected-framework-6-pillars
[4] AWS Well-Architected Framework | Umbrex  
    https://umbrex.com/resources/frameworks/information-technology-frameworks/aws-well-architected-framework
[5] AWS Well-Architected Framework - Scaler Topics  
    https://www.scaler.com/topics/aws/aws-well-architected-framework
[6] The 6 Pillars of the AWS Well-Architected Framework | AWS Partner Network (APN) Blog  
    https://aws.amazon.com/blogs/apn/the-5-pillars-of-the-aws-well-architected-framework
[7] AWS Well-Architected Framework: 6 Key Pillars  
    https://www.icertglobal.com/blog/aws-well-architected-framework-6-key-pillars-blog
[8] 6 Pillars of AWS Well-Architected Framework - RenovaCloud  
    https://renovacloud.com/en/aws-well-architected-framework-6-pillars-explained
[9] AWS Well-Architected Framework: Six Key Pillars | Cloudticity  
    https://www.cloudticity.com/blog/aws-war-pillars
[10] Understanding the Six AWS Well-Architected Pillars of Successful Architectures  
    https://theserverlessedge.com/how-to-pick-your-favourite-aws-well-architected-pillar
[11] AWS Well-Architected Framework  
    https://devopedia.org/aws-well-architected-framework
[12] AWS Well-Architected Framework | ClearDATA  
    https://cspm.cleardata.com/cleardata-blog/blog/do-you-need-an-aws-well-architected-framework-review
[13] Understanding the AWS Well-Architected Framework | Grasp  
    https://grasp.study/courses/9a77f789-3b1f-4aac-8ab6-1f93dc306eac/modules/9e5c84c6-6e9b-4038-8d8c-10e07ef5e2da/lessons/e9a6140b-10e4-453a-bc94-11011d6006ff
[14] AWS Well-Architected Framework Pillars: 6 Real Trade-Offs | Towards The Cloud  
    https://towardsthecloud.com/blog/aws-well-architected-framework-pillars
[15] The 6 Pillars of AWS Well-Architected Framework Explained  
    https://www.edureka.co/blog/6-pillars-of-aws-well-architected-framework
[16] Well-Architected Pillars by AWS  
    https://autimo.com/aws-well-architected-pillars
[17] The AWS Well-Architected Framework Explained  
    https://mkabumattar.com/blog/post/aws-well-architected-framework-explained
[18] AWS Well-Architected Framework: 6 Pillars Explained - GlobeSign  
    https://www.globesign.com/blog/aws-well-architected-framework-6-pillars
[19] The Main Pillars of an AWS Well-Architected Framework  
    https://digitalcloud.training/main-pillars-of-an-aws-well-architected-framework
[20] AWS Well-Architected Framework - 6 Pillars (2026)  
    https://www.netcomlearning.com/blog/aws-well-architected-framework
[21] The 6 Pillars of the AWS Well-Architected Framework  
    https://www.linkedin.com/pulse/6-pillars-aws-well-architected-framework-vintageglobal-ibave
[22] 6 pillars of AWS Well-Architected Framework | CodeSuite  
    https://codesuite.org/blogs/6-pillars-of-aws-well-architected-framework
[23] AWS Well-Architected Framework: What it is, and how to use it | Pluralsight  
    https://www.pluralsight.com/resources/blog/cloud/aws-well-architected-framework-explained
[24] The Six Pillars of AWS Well-Architected Framework - DEV Community  
    https://dev.to/aws-builders/the-six-pillars-of-aws-well-architected-framework-1a4o
[25] AWS Well-Architected Framework: Basics, Principles, and Benefits - ProsperOps  
    https://www.prosperops.com/blog/aws-well-architected-framework
[26] AWS Well-Architected Framework: 6 Key Pillars  
    https://www.icertglobal.com/blog/aws-well-architected-framework-6-key-pillars-blog
[27] AWS Well-Architected Framework Explained: 6 Pillars and a Real-World Example | AWS Builder Center  
    https://builder.aws.com/content/3LHj0emmflVHTzj8ZbYpPpgxiaU/aws-well-architected-framework-explained-6-pillars-and-a-real-world-example
[28] The pillars of the framework - AWS Well-Architected Framework  
    https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/the-pillars-of-the-framework.html
[29] AWS Well-Architected Framework Explained | 6 Pillars Deep Dive | SAA-C03 & CLF-C02  
    https://www.youtube.com/watch?v=NHPhWLvqWOs
[30] What is AWS Well-Architected Framework? - AWS Well-Architected  
    https://docs.aws.amazon.com/wellarchitected/latest/userguide/waf.html

# What are the pillars of the AWS Well-Architected Framework and what does each one cover?

The AWS Well-Architected Framework consists of six core pillars: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, and Sustainability [1][2][3]. Neglecting these pillars makes it challenging to build a system that delivers on expectations and requirements [1].

**Operational Excellence** focuses on running, monitoring, and continuously improving the supporting processes of systems within AWS [2]. This pillar emphasizes managing and automating operations to deliver business value through operations as code and frequent iterative changes [3]. It involves building software applications while continuously delivering great customer experiences [4]. Key areas include organization, preparation, operation, and evolution [6]. The guiding question for this pillar is whether a team can change and operate a workload safely [9]. Practical examples include using AWS CloudFormation to template infrastructure and Amazon CloudWatch for automated alarm thresholds [6].

**Security** is paramount in protecting information, systems, and assets [3]. Implementing a strong identity foundation, enabling traceability, and automating security best practices are crucial components [3]. The pillar focuses on protecting workloads, identities, systems, and data through risk assessment and mitigation strategies [7]. The primary question it drives is which control model reduces risk without blocking delivery [9]. Best practices include establishing a common language for discussing architectural decisions and identifying risks in technology portfolios [10].

**Reliability** defines the ability of a workload to perform its intended functions correctly and continue throughout its life cycle [4]. The focus here is on the system's ability to recover from failures and dynamically meet changing demands [3]. Fundamental principles include automatic recovery from failure and horizontal scaling [3]. Strategies involve maintaining availability, recovering from failures, and meeting workload requirements [6]. It includes the ability to operate and test the workload, as well as strategies for recovery from disruptions [4]. The guiding question asks which failures a workload must survive or recover from [9]. Treating architecture as a living artifact and marking milestones at key changes are also part of this process [12].

**Performance Efficiency** advocates for the efficient use of computing resources to meet system requirements and adapt to technology evolution [3]. It emphasizes the need for serverless architectures and global deployment strategies [3]. The focus is on using cloud resources efficiently as demand changes [9]. The technical shape must match latency and throughput targets [9]. Key AWS services associated with this pillar include Amazon EC2, AWS Lambda, and Amazon CloudFront [6].

**Cost Optimization** aims to deliver business value at the lowest sensible cost [9]. It emphasizes the efficient use of computing resources and reducing environmental impact [5]. The guiding question addresses who owns spend and whether it tracks to business value [9]. Best practices help organizations fine-tune resources and design patterns to curb costs [5].

**Sustainability** focuses on reducing energy use and total resource demand [9]. It involves sustainable growth and ensuring a brighter future for everyone and everything depending on our planet for survival [5]. This pillar helps organizations reduce resource intensity without harming the workload [9]. It is noted as one of the most commonly forgotten pillars, added in 2021 [8].

The framework provides a consistent approach to evaluating systems against qualities expected from modern cloud-based systems [13]. It documents foundational questions that help understand if a specific architecture aligns well with cloud best practices [13]. Organizations can use the framework to identify risks, assess design decisions, and prioritize improvements throughout a workload's lifecycle [6]. Reviews help organizations optimize their cloud setup, ensuring it is robust, cost-effective, and aligned with short and long-term business objectives [2]. The framework allows teams to establish a common language for discussing architectural decisions across teams [10]. It also enables tracking improvements over time by conducting reviews at milestones [10]. Security and operational excellence are generally not traded off against the other pillars [13].

## Sources

[1] The pillars of the framework - AWS Well-Architected Framework  
    https://docs.aws.amazon.com/wellarchitected/latest/framework/the-pillars-of-the-framework.html
[2] AWS Well-Architected Framework | ClearDATA  
    https://cspm.cleardata.com/cleardata-blog/blog/do-you-need-an-aws-well-architected-framework-review?hs_amp=true
[3] 6 pillars of AWS Well-Architected Framework | CodeSuite  
    https://codesuite.org/blogs/6-pillars-of-aws-well-architected-framework
[4] AWS Well-Architected Framework Explained: 6 Pillars and a Real-World Example | AWS Builder Center  
    https://builder.aws.com/content/3LHj0emmflVHTzj8ZbYpPpgxiaU/aws-well-architected-framework-explained-6-pillars-and-a-real-world-example
[5] AWS Well-Architected Framework: What it is, and how to use it | Pluralsight  
    https://www.pluralsight.com/resources/blog/cloud/aws-well-architected-framework-explained
[6] AWS Well-Architected Framework: 6 Key Pillars  
    https://www.icertglobal.com/blog/aws-well-architected-framework-6-key-pillars-blog
[7] AWS Well-Architected Framework: Guide on 6 Pillars – NIX United  
    https://nix-united.com/blog/aws-well-architected-framework-guide
[8] anuagarwaluk/AWS-Well-Architected-Framework-Review-Architecting-for-Excellence  
    https://github.com/anuagarwaluk/AWS-Well-Architected-Framework-Review-Architecting-for-Excellence
[9] AWS Well-Architected Framework Pillars: 6 Real Trade-Offs | Towards The Cloud  
    https://towardsthecloud.com/blog/aws-well-architected-framework-pillars
[10] AWS Well-Architected Framework  
    https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
[11] AWS Well-Architected Framework - AWS Well-Architected Framework  
    https://wa.aws.amazon.com/
[12] AWS Well-Architected Framework  
    https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
[13] What is AWS Well-Architected Framework? - AWS Well-Architected  
    https://docs.aws.amazon.com/wellarchitected/latest/userguide/waf.html
[14] Announcing updates to the AWS Well-Architected Framework | AWS Architecture Blog  
    https://aws.amazon.com/blogs/architecture/announcing-updates-to-the-aws-well-architected-framework
[15] g1c4buMm/aws-security-tracker  
    https://github.com/g1c4buMm/aws-security-tracker

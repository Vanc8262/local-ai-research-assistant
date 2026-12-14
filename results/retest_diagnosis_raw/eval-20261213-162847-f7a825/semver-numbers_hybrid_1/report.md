# In semantic versioning, what do the three numbers of a version such as 2.4.1 mean, and when should each be increased?

In Semantic Versioning (SemVer), a version number like `2.4.1` consists of three distinct integer segments structured as `MAJOR.MINOR.PATCH` [1], [2]. Each number communicates the nature and risk of changes made in that release, acting as a contract for consumers and dependency managers [1], [12], [13].

### 1. MAJOR Version (the first number, e.g., `2` in `2.4.1`)
* **What it means:** It signifies breaking changes or backward-incompatible modifications to the public API (such as removing functions/endpoints, renaming fields, or altering required parameters) [9], [16], [28]. Code written for an older major version may fail or require manual migration to work with the new release [9], [12], [16].
* **When to increase:** Increment the major version when you introduce any change that breaks backward compatibility [9], [13]. Per formatting rules, when the major version is incremented, all numbers to its right (`MINOR` and `PATCH`) must reset to zero (e.g., `2.4.1` becomes `3.0.0`) [2], [5], [23].

### 2. MINOR Version (the middle number, e.g., `4` in `2.4.1`)
* **What it means:** It signals the addition of new functionality, features, or optional parameters in a backward-compatible manner [16], [24], [28]. Existing code and integrations will continue to work without disruption, while new capabilities become available [2], [9], [16]. Additionally, marking an existing public API feature as *deprecated* typically falls under a minor version update [5], [23], [28].
* **When to increase:** Increment the minor version when you add new backward-compatible features or deprecate existing ones [1], [5], [23]. When the minor version goes up, the `PATCH` number resets to zero (e.g., `2.4.1` becomes `2.5.0`) [5], [23].

### 3. PATCH Version (the last number, e.g., `1` in `2.4.1`)
* **What it means:** It indicates backward-compatible bug fixes, security patches, or error corrections that do not alter the public API or introduce new features [1], [9], [11], [16]. Behavior is corrected to match documentation, making these updates generally safe to apply immediately [1], [12].
* **When to increase:** Increment the patch version when you release backward-compatible bug or security fixes [1], [11], [13].

## Sources

[1] Semantic Versioning Explained: What Major, Minor and Patch Mean - 4Internet  
    https://www.4internet.com/internet-blog/semantic-versioning-explained-what-major-minor-and-patch-mean
[2] Semantic Versioning Explained: What a Number Like 2.4.1 Actually Tells You  
    https://cursa.app/en/article/semantic-versioning-explained-what-a-number-like-2-4-1-actually-tells-you
[3] What Do Version Numbers Mean? SemVer in 1 Minute  
    https://www.youtube.com/watch?v=n0q6XDj0vEg
[4] Semantic Versioning Explained  
    https://www.fosshub.com/resources/development/semantic-versioning
[5] Semantic Versioning (SemVer): Major, Minor, Patch  
    https://fenbs.ai/blog/semantic-versioning
[6] Semantic Versioning (SemVer) | Insightful Data Lab  
    https://insightful-data-lab.com/2026/02/19/semantic-versioning
[7] Semantic Versioning (SemVer) | Glossary | Atomic Glue  
    https://atomicglue.co/glossary/semantic-versioning
[8] Semantic Versioning Explained: How MAJOR.MINOR.PATCH Works - Factor Software  
    https://www.factor-software.com/semantic-versioning-explained/index.html
[9] Understanding Semantic Versioning: Why Version Numbers Have Three Parts | Appworks Insights  
    https://appworkstechnologies.in/blog/understanding-semantic-versioning-why-version-numbers-have-three-parts
[10] CodexBel on Facebook: "🚀 Semantic Versioning: MAJOR.MINOR.PATCH 💻🔥 Ever wondered what numbers like "1.2.3" mean in software…"  
    https://www.facebook.com/61593572927736/posts/-semantic-versioning-majorminorpatch-ever-wondered-what-numbers-like-123-mean-in/122120500437452430
[11] Semantic Versioning: Meaning, Rules, and Examples for Software  
    https://emergent.sh/glossary/semantic-versioning
[12] Semantic Versioning — The MINOR Bump That Broke Checkout  
    https://thecodeforge.io/devops/semantic-versioning-explained
[13] Semantic Versioning (SemVer) - Blockchain Glossary  
    https://chainscorelabs.com/glossary/ai-agents-and-agentic-finance/agent-governance-and-upgradability/semantic-versioning-semver
[14] Alex Xu on X: "What do version numbers mean? Semantic Versioning (SemVer) is a versioning scheme for software that aims to convey meaning about the underlying changes in a release. 🔹 SemVer uses a three-part version number: MAJOR.MINOR.PATCH. - MAJOR version: Incremented when there are incompa… / X  
    https://x.com/alexxubyte/status/1811055328186020008?lang=en
[15] ByteByteGo | What do version numbers mean?  
    https://bytebytego.com/guides/what-do-version-numbers-mean
[16] Semantic Versioning: Strategy and Automation - Library  
    https://grizzlypeaksoftware.com/library/semantic-versioning-strategy-and-automation-gdzj38eb
[17] Software Engineering Fundamentals: Making Sense of Semantic Versioning | Bosh’s Tech Exploration Notes  
    https://notes.boshkuo.com/en/blog/semver
[18] What Is Semantic Versioning (SemVer)?  
    https://apidog.com/blog/semantic-versioning
[19] Medium  
    https://medium.com/@aliakbarhosseinzadeh/a-beginners-guide-to-semantic-versioning-semver-e0dc8c11db49
[20] Semantic Versioning Explained  
    https://blog.openreplay.com/semantic-versioning-explained
[21] Semantic Versioning (SemVer) | CenterConsulting  
    https://www.centerconsulting.com/code-library/concepts/semantic-versioning
[22] What is semantic versioning? Definition, Examples and Best Practices · AnnounceKit  
    https://announcekit.app/glossary/semantic-versioning
[23] Semantic Versioning: Major, Minor and Patch Explained  
    https://www.osbbd.com/explainers/semantic-versioning
[24] Software Release Versioning Best Practices for Teams | Wingify  
    https://wingify.com/blog/software-release-versioning
[25] Improving our engineering best practices with semantic versioning  
    https://www.tiny.cloud/blog/improving-our-engineering-best-practices-with-semantic-versioning
[26] What is Semantic Versioning? | Definition | Axway Blog  
    https://blog.axway.com/learning-center/apis/api-management/what-is-semantic-versioning/amp
[27] Semantic Versioning Explained: MAJOR.MINOR.PATCH & How to Version Your Code Right - Business Compass LLC  
    https://knowledge.businesscompassllc.com/semantic-versioning-explained-major-minor-patch-how-to-version-your-code-right
[28] Semantic Versioning for APIs: A Complete Guide to SemVer Best - Zuplo  
    https://zuplo.com/learning-center/semantic-api-versioning
[29] Major vs Minor Versions Explained: Software and SharePoint Insights  
    https://www.m365.fm/blog/major-vs-minor-versions-explained-software-and-sharepoint-insights
[30] Semantic Versioning & Conflicts — Understand semantic versioning and dependency conflicts at a high level (intro) - Java | Varsity Tutors  
    https://www.varsitytutors.com/learner/subjects/java/lessons/semantic-versioning-and-conflicts

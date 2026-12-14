# In semantic versioning, what do the three numbers of a version such as 2.4.1 mean, and when should each be increased?

In Semantic Versioning (SemVer), a version number like **2.4.1** is structured as **MAJOR.MINOR.PATCH**, where each part is a separate integer [1]. These three numbers communicate the nature of the changes made in a release and help users estimate the risk of upgrading [3, 10].

### 1. MAJOR Version (the `2` in 2.4.1)
* **What it means:** It indicates incompatible changes to the public API (breaking changes) [1, 2]. Examples include removing a feature or function, altering a function signature, dropping support for a platform, or making any modification that causes existing consumer code to stop working or fail without modification [1, 5, 9, 10].
* **When to increase:** Increase the MAJOR version when you introduce a breaking change to the software's public interface [1].
* **Effect on users:** Existing code may break or require rewrites before upgrading [1, 9]. (Note: Per SemVer rules, when the MAJOR number is incremented, all numbers to its right—MINOR and PATCH—reset to zero) [1, 6].

### 2. MINOR Version (the `4` in 2.4.1)
* **What it means:** It indicates that new functionality or features have been added in a backward-compatible manner [1, 2]. Existing code continues to work without disruption, while new options or APIs become available [1, 10]. This can also include marking a public API element as deprecated [6].
* **When to increase:** Increase the MINOR version when you add new features or capabilities without breaking backward compatibility [1, 13].
* **Effect on users:** Existing code keeps working safely, and new capabilities become available [1, 13]. (When the MINOR version is incremented, the PATCH number resets to zero) [6].

### 3. PATCH Version (the `1` in 2.4.1)
* **What it means:** It indicates backward-compatible bug fixes [1, 2]. A patch version only corrects or fixes existing functionality and internal behavior without introducing new features, behavior, or API surface changes [5, 7, 10].
* **When to increase:** Increase the PATCH version when you make backwards-compatible bug fixes or corrections to existing behavior [1, 7].
* **Effect on users:** Existing code keeps working and functions better because defects have been removed safely [1].

## Sources

[1] Semantic Versioning Explained: What a Number Like 2.4.1 Actually Tells You  
    https://cursa.app/en/article/semantic-versioning-explained-what-a-number-like-2-4-1-actually-tells-you
[2] What Do Version Numbers Mean? SemVer in 1 Minute  
    https://www.youtube.com/watch?v=n0q6XDj0vEg
[3] Semantic Versioning Explained  
    https://www.fosshub.com/resources/development/semantic-versioning
[4] Semantic Versioning Explained: How MAJOR.MINOR.PATCH Works - Factor Software  
    https://www.factor-software.com/semantic-versioning-explained/index.html
[5] Semantic Versioning: Strategy and Automation - Library  
    https://www.grizzlypeaksoftware.com/library/semantic-versioning-strategy-and-automation-gdzj38eb
[6] Semantic Versioning (SemVer): Major, Minor, Patch  
    https://fenbs.ai/blog/semantic-versioning
[7] Semantic versioning rules for software management  
    https://baalkikhaal.github.io/2020/05/29/Semantic-versioning-rules-for-software-management.html
[8] Semantic Versioning (SemVer) - Blockchain Glossary  
    https://chainscorelabs.com/glossary/ai-agents-and-agentic-finance/agent-governance-and-upgradability/semantic-versioning-semver
[9] Introduction to Semantic Versioning (SemVer): A Guide to Reliable Software Versioning — w3tutorials.net  
    https://www.w3tutorials.net/blog/introduction-to-semantic-versioning
[10] Understanding Semantic Versioning: Why Version Numbers Have Three Parts | Appworks Insights  
    https://appworkstechnologies.in/blog/understanding-semantic-versioning-why-version-numbers-have-three-parts
[11] ByteByteGo | What do version numbers mean?  
    https://bytebytego.com/guides/what-do-version-numbers-mean
[12] Alex Xu on X: "What do version numbers mean? Semantic Versioning (SemVer) is a versioning scheme for software that aims to convey meaning about the underlying changes in a release. 🔹 SemVer uses a three-part version number: MAJOR.MINOR.PATCH. - MAJOR version: Incremented when there are incompa… / X  
    https://x.com/alexxubyte/status/1811055328186020008?lang=en
[13] Semantic Versioning (SemVer) | Insightful Data Lab  
    https://insightful-data-lab.com/2026/02/19/semantic-versioning
[14] What Is Semantic Versioning (SemVer)?  
    https://apidog.com/blog/semantic-versioning
[15] What is semantic versioning? Definition, Examples and Best Practices · AnnounceKit  
    https://announcekit.app/glossary/semantic-versioning

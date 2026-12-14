# In semantic versioning, what do the three numbers of a version such as 2.4.1 mean, and when should each be increased?

In Semantic Versioning (SemVer), a version number is structured as **`MAJOR.MINOR.PATCH`** (such as `2.4.1`) [1, 8]. Each part is a non-negative integer that increases numerically [2, 3] to communicate the nature of the changes made in that release [4, 11].

### 1. MAJOR Version (The first number, e.g., the `2` in `2.4.1`)
* **Meaning:** It indicates incompatible changes to the public API (breaking changes) [1, 2, 3]. This includes removing functions, changing method signatures, renaming exports, or altering behavior in a way that will break existing code written against older versions [5, 10, 15].
* **When to increase:** You must increment the major version when you introduce backward-incompatible changes [4, 6]. When the major version is incremented, both the minor and patch versions must be reset to `0` [4, 6].
* **Impact:** Upgrading requires caution and manual migration, as old code may no longer work [13, 15].

### 2. MINOR Version (The middle number, e.g., the `4` in `2.4.1`)
* **Meaning:** It indicates the addition of new functionality (such as new features, optional parameters, or new exports) in a backward-compatible manner [1, 2, 3, 10]. Existing code will continue to work exactly as before without being disrupted [13, 14]. marking public API functionality as deprecated also requires a minor version increment [6].
* **When to increase:** You increment the minor version when you introduce new, backward-compatible features or improvements to the public API [4, 6, 9]. (Note that when a minor version is incremented, the patch version resets to `0` [5, 6, 12]).
* **Impact:** Upgrading is generally low risk and safe, giving users access to new optional features while keeping old calls intact [12, 13].

### 3. PATCH Version (The last number, e.g., the `1` in `2.4.1`)
* **Meaning:** It represents backward-compatible bug fixes and security patches [1, 2, 3, 9]. These changes correct incorrect behavior or fix internal issues without altering the observable public API surface or adding new functionality [5, 10, 12].
* **When to increase:** You increment the patch version when you make backward-compatible bug fixes [1, 2, 3].
* **Impact:** This is the smallest and safest change [13, 14].

## Sources

[1] What Do Version Numbers Mean? SemVer in 1 Minute  
    https://www.youtube.com/watch?v=n0q6XDj0vEg
[2] Semantic Versioning 2.0.0 | Ethereum Improvement Proposals  
    https://eips.ethereum.org/assets/eip-7577/semver
[3] Semantic Versioning 2.0.0 | Semantic Versioning  
    http://semver.org/spec/v2.0.0.html
[4] Semantic Versioning 2.0.0 | Semantic Versioning  
    https://docs.kilvn.com/semver/spec/v2.0.0.html
[5] SemVer Explained: The Semantic Versioning Rules | Relic  
    https://relic.space/blog/semantic-versioning
[6] Semantic Versioning 2.0.0 | Semantic Versioning  
    https://links.esri.com/semver
[7] Semantic Versioning Explained: ^, ~ and 0.x | Developer Tools  
    https://techloghub.com/blog/semantic-versioning-explained
[8] Semantic Versioning (SemVer) - Blockchain Glossary  
    https://chainscorelabs.com/glossary/ai-agents-and-agentic-finance/agent-governance-and-upgradability/semantic-versioning-semver
[9] Semantic Versioning | Cybersecurity | CodePath Guides  
    https://guides.codepath.org/websecurity/Semantic-Versioning.md
[10] Semantic Versioning: Breaking Changes Guide 2026 — PkgPulse Guides  
    https://www.pkgpulse.com/blog/semantic-versioning-guide-breaking-changes-2026
[11] Alex Xu on X: "What do version numbers mean? Semantic Versioning (SemVer) is a versioning scheme for software that aims to convey meaning about the underlying changes in a release. 🔹 SemVer uses a three-part version number: MAJOR.MINOR.PATCH. - MAJOR version: Incremented when there are incompa… / X  
    https://x.com/alexxubyte/status/1811055328186020008?lang=en
[12] Semantic Versioning: What Major.Minor.Patch Promises · Carets  
    https://carets.app/articles/semantic-versioning-major-minor-patch-explained
[13] Semantic Versioning — The MINOR Bump That Broke Checkout  
    https://thecodeforge.io/devops/semantic-versioning-explained
[14] What Is Semantic Versioning (SemVer)?  
    https://apidog.com/blog/semantic-versioning
[15] Medium  
    https://medium.com/@arham_30077/understanding-semantic-versioning-semver-a-simple-guide-20d4992105ba

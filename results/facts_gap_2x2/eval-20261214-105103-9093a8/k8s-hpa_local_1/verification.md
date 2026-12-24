# Citation check

- Claims: 7
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (7 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 10 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 3 sources) The Horizontal Pod Autoscaler decides how many replicas to run by calculating the desired replica count based on metrics that must decrease as the pod count increases. [1][2][3] (inherited)
  - [1] supported. The source explicitly states that metrics must decrease as pod count increases because the desired replica count is derived from the ratio of target to current values.
  - [2] unsupported. The source describes HPA scaling when metrics exceed thresholds (increase as pod count increases), whereas the claim incorrectly states metrics must decrease as pod count increases.
  - [3] unsupported. The source states that the HPA scales up when metrics like CPU usage increase, whereas the claim incorrectly asserts that metrics must decrease as pod count increases.
- **supported** (1 of 3 sources) The autoscaler uses the maximum replica count across all defined metrics to determine the final number of pods. [1][2][3] (inherited)
  - [1] supported. The source explicitly states that the maximum replica count across all metrics is used to calculate the desired replica count.
  - [2] unsupported. The provided text explains how the HPA works but does not mention the specific rule of using the maximum replica count across all defined metrics.
  - [3] unsupported. The provided text describes how HPA scales based on individual metrics but does not mention taking the maximum replica count across multiple metrics.
- **supported** (1 of 3 sources) It calculates this by multiplying the ratio between the target value and the current value by the current number of pods. [1][2][3] (inherited)
  - [1] supported. The source explicitly states the formula matches the claim exactly.
  - [2] unsupported. The source explains that HPA uses a control loop comparing current vs target values to determine scaling but does not explicitly state the specific calculation formula involving multiplying the ratio by the current number of pods.
  - [3] unsupported. The provided text describes the general logic of scaling but does not contain the specific mathematical formula involving 'ratio between the target value and the current value' multiplied by the 'current number of pods'.
- **supported** (1 of 3 sources) The spec defines an upper limit called maxReplicas which cannot be less than minReplicas. [1][2][3] (inherited)
  - [1] supported. The passage explicitly states that maxReplicas cannot be less than minReplicas.
  - [2] unsupported. The provided passages describe examples where maxReplicas is greater than minReplicas but never explicitly state the rule that maxReplicas cannot be less than minReplicas.
  - [3] partial. the decider doubts it (p 0.67, confidence 0.08); The passage explicitly defines maxReplicas and minReplicas as distinct attributes without stating a constraint that maxReplicas must be greater than or equal to minReplicas, but standard interpretation of these terms implies the limit cannot be lower than the minimum.
- **supported** (2 of 3 sources) The autoscaler periodically queries the Resource Metrics API for core metrics like CPU and memory usage. [1][2][3] (inherited)
  - [1] unsupported. The provided text describes the HPA configuration and API fields but does not mention that the autoscaler actively queries the Resource Metrics API.
  - [2] supported. The source explicitly states that the HPA periodically queries the Resource Metrics API for core metrics such as CPU and memory.
  - [3] supported. The passage confirms the HPA uses the Metrics API to collect and expose metrics for autoscaling.
- **supported** (1 of 3 sources) It can also query the Custom Metrics API for application-specific metrics if available. [1][2][3] (inherited)
  - [1] unsupported. The provided passages describe the HorizontalPodAutoscaler configuration fields but do not mention querying the Custom Metrics API.
  - [2] supported. The passage explicitly states that the HPA queries the Custom Metrics API for application-specific metrics.
  - [3] unsupported. The provided text mentions querying the Custom Metrics API in the claim but does not contain this information in the passages, which instead focus on the standard Metrics Server and Resource metrics.
- **supported** (1 of 3 sources) Scaling up and down happens based on whether the observed metrics are above or below their respective targets . [1][2][3]
  - [1] unsupported. The provided text defines the behavior fields and metrics but does not explicitly state that scaling triggers occur based on whether metrics are above or below targets.
  - [2] partial. the decider doubts it (p 0.04, confidence 0.78); The text confirms that scaling actions are triggered based on metrics being above or below targets, preventing immediate conflicting reactions.
  - [3] supported. The source explicitly states that scaling up occurs when metrics exceed targets and scaling down occurs when they fall below.

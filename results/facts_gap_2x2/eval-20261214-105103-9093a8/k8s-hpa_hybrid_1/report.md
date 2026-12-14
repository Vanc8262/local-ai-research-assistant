# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

The Kubernetes Horizontal Pod Autoscaler (HPA) decides how many replicas to run by periodically querying metric sources (such as the resource metrics API for CPU and memory, or a custom metrics API) [2, 10], averaging the values across all targeted pods, and applying a mathematical formula [2, 3, 5].

### The Core Calculation
Every sync period (which defaults to 15 seconds), the HPA controller computes the desired number of replicas using the following formula [2]:

$$\text{desiredReplicas} = \lceil \text{currentReplicas} \times \left(\frac{\text{currentMetricValue}}{\text{desiredMetricValue}}\right) \rceil$$ [3]

* **Ratio Calculation:** The controller takes the mean (average) of the utilization or raw metric value across all targeted pods and divides it by the target value [3]. If it is lower than the target value, the ratio is less than $1.0$ and the HPA scales down [3, 7].
* **Rounding:** The result is rounded up to the next integer using the ceiling ($\lceil \rceil$) function [2, 5].
* **Multiple Metrics:** If multiple metrics are specified in the HPA configuration, the controller calculates the desired replica count independently for each metric and selects the maximum value as the final target count [5].

### Boundaries, Tolerances, and Behavioral Rules
Once the raw desired replica count is calculated, the HPA applies several adjustments and constraints before updating the workload:

* **Clamping to Limits:** The calculated value is strictly clamped between the `minReplicas` and `maxReplicas` boundaries defined in the HPA manifest [2, 5].
* **Tolerance Threshold:** To prevent unnecessary jitter and minor fluctuations, the control plane skips any scaling action if the calculated usage ratio is sufficiently close to $1.0$ (falling within a default tolerance of 10%, or $0.1$) [2, 3].
* **Stabilization Windows and Scaling Policies:**
  * **Scale-up:** Typically acts immediately (with a default scale-up stabilization window of 0 seconds) and can add capacity rapidly based on configured policies [2].
  * **Scale-down:** To prevent rapid oscillations when loads dip briefly, scale-down operations look at the highest recommendation observed over a stabilization window (which defaults to 300 seconds / 5 minutes), ensuring that capacity is released gradually rather than abruptly [2, 5].

## Sources

[1] Horizontal Pod Autoscaler Watches a target metric and adjusts the ...  
    https://www.facebook.com/joyatrestech/posts/three-tools-one-question-how-do-you-size-and-scale-a-pod-correctlymost-engineers/1624386503025311
[2] How does the HorizontalPodAutoscaler decide how many replicas to run, and why does it sometimes oscillate? | OpsResolve  
    https://www.opsresolve.com/interview/kubernetes/how-does-the-horizontalpodautoscaler-decide-how-many-replicas-to-run-a
[3] Horizontal Pod Autoscaling | Kubernetes  
    https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale#how-does-a-horizontalpodautoscaler-work
[4] How to Use Kubernetes Horizontal Pod Autoscaler? - GeeksforGeeks  
    https://www.geeksforgeeks.org/how-to-use-kubernetes-horizontal-pod-autoscaler
[5] Horizontal Pod Autoscaler | CloudBolt  
    https://www.cloudbolt.io/kubernetes-autoscaling/horizontal-pod-autoscaler
[6] Kubernetes HPA [Horizontal Pod Autoscaler] Guide  
    https://spacelift.io/blog/kubernetes-hpa-horizontal-pod-autoscaler
[7] Horizontal Pod AutoScaling in Kubernetes with Examples- Scaler Topics  
    https://www.scaler.com/topics/hpa-kubernetes
[8] HorizontalPodAutoscaler Walkthrough | Kubernetes  
    https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough
[9] Kubernetes Horizontal Pod Autoscaler (HPA)  
    https://www.perfectscale.io/blog/kubernetes-horizontal-pod-autoscaler-hpa
[10] Kubernetes Horizontal Pod Autoscaler | Afaan Ashiq  
    https://www.afaanashiq.com/kubernetes/kubernetes-horizontal-pod-autoscaler

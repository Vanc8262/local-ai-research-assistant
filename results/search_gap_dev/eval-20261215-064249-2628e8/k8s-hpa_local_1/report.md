# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

Kubernetes Horizontal Pod Autoscaler (HPA) decides how many replicas to run using a control loop that runs intermittently, typically every 15 seconds [2][4][5]. During each cycle, the controller queries the Metrics API for current metric values across all target pods and compares them against the target values defined in the HPA spec [6]. It then calculates the desired replica count using the core formula: `desiredReplicas = ceil[currentReplicas * (currentMetricValue / desiredMetricValue)]` [1][2][4][6][10]. For example, if there are 3 replicas running at 90% CPU utilization with a target of 70%, the calculation is `ceil[3 x (90 / 70)]`, which equals 4 replicas [1]. Similarly, with 2 replicas at 80% CPU against a 50% target, the result is `ceil(2 * (80/50)) = 4` replicas [2]. When multiple metrics are specified, the calculation is performed for each metric, and the largest of the resulting desired replica counts is chosen [3]. The final desired replica count is subject to constraints set in the HPA spec, such as `minReplicas` and `maxReplicas` [6]. Additionally, a tolerance threshold may be applied where no scaling action occurs if the ratio falls within ±10% of 1.0 [4]. Scale-up actions are immediate by default, while scale-down actions wait for a stabilization window, often 5 minutes (300 seconds), to avoid reacting to transient spikes [4][9]. The controller adjusts the replica count on the target workload, such as a Deployment or StatefulSet, but does not apply to objects like DaemonSets [4][5]. If the current metric value exceeds the desired metric value, indicating high load, the autoscaler increases the number of pods; conversely, if load decreases, it reduces the number of pods down to the configured minimum [9].

## Sources

[1] Kubernetes Horizontal Pod Autoscaler (HPA)  
    https://www.perfectscale.io/blog/kubernetes-horizontal-pod-autoscaler-hpa
[2] How to Set Up Kubernetes Horizontal Pod Autoscaler Based on CPU and Memory  
    https://oneuptime.com/blog/post/2026-02-20-kubernetes-hpa-cpu-memory/view
[3] Medium  
    https://medium.com/@tejasudheerkumar/kubernetes-deep-dive-mastering-horizontal-pod-autoscaling-hpa-4f02bfdbd0ec
[4] Kubernetes HPA: How Horizontal Pod Autoscaling Saves Cost  
    https://cast.ai/blog/what-is-kubernetes-hpa-and-how-can-it-help-you-save-on-the-cloud
[5] Horizontal Pod Autoscaling - Kubernetes  
    https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
[6] Cluster Autoscaler vs Horizontal Pod Autoscaler: We Run Both in Production | Tasrie IT Services  
    https://tasrieit.com/blog/cluster-autoscaler-vs-horizontal-pod-autoscaler-2026
[7] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[8] Horizontal Pod Autoscaling - Kubernetes  
    https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
[9] Horizontal Pod Autoscaler - Amazon EKS  
    http://docs.aws.amazon.com/eks/latest/userguide/horizontal-pod-autoscaler.html
[10] Horizontal Pod Autoscaling in Kubernetes: 2026 Setup Guide  
    https://khimananda.com/blog/horizontal-pod-autoscaling-in-kubernetes
[11] Horizontal Pod Autoscaling in Kubernetes: 2026 Production Guide  
    https://kokil.com.np/blog/horizontal-pod-autoscaling-in-kubernetes
[12] blog/posts/2026-11-19-how-to-migrate-hpa-manifests-from ... - GitHub  
    https://github.com/OneUptime/blog/blob/master/posts/2026-11-19-how-to-migrate-hpa-manifests-from-autoscaling-v2beta2-to-autoscaling-v2-without-behavior-drift/validation-summary.md
[13] ReplicationController  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/core/replication-controller-v1/index
[14] Kubernetes - HPA metrics - memory & cpu together - Stack Overflow  
    https://stackoverflow.com/questions/59244517/kubernetes-hpa-metrics-memory-cpu-together

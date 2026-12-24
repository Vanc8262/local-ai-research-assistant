# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

The Kubernetes Horizontal Pod Autoscaler (HPA) decides how many replicas to run by executing a reconciliation loop that typically runs every 15 seconds [2]. During each cycle, the controller queries the Metrics API for current utilization values and applies a proportional algorithm [2]. The core calculation uses the formula: `desiredReplicas = ceil[currentReplicas * (currentMetricValue / desiredMetricValue)]` [2]. This formula multiplies the current number of replicas by the ratio of the current metric value to the target metric value [1]. For example, if there are 3 pods and the current CPU utilization is 80% against a 50% target, the calculation results in `ceil[3 * (80/50)]`, which equals 5 pods needed [1]. If the current metric value exceeds the desired metric value, the number of replicas increases [11]. Conversely, if the current metric value is lower than the desired metric value, the number of replicas decreases [11]. The controller takes the mean of the utilization across all targeted Pods to produce a ratio used to scale the number of desired replicas [9]. When multiple metrics are specified, the HPA calculates the desired replica count for each metric independently and then selects the largest value as the final desired replica count [3]. The HPA also considers the `minReplicas` and `maxReplicas` values specified in the definition to ensure the replica count stays within configured bounds [6]. Before applying changes, the controller applies a tolerance threshold; specifically, it skips any scaling action if the ratio falls within ±10% of 1.0 [16]. Additionally, the control plane skips scaling actions if the new ratio reverses the scale direction or is within the configurable tolerance [9]. To avoid rapid fluctuations due to dynamic load patterns, the HPA employs a stabilization window before scaling down [4]. The HPA updates the API data store with the calculated number of replicas, and the deployment control loop subsequently watches for these changes to update the ReplicaSet [10]. The HPA continuously monitors the metrics server for resource usage, usually at intervals of 15 seconds, and compares the observed average CPU or memory usage against the target defined in the manifest [15]. The controller ensures that the number of replicas remains within the defined minimum and maximum limits while adjusting to maintain the target utilization [19]. If the current usage significantly exceeds the target, the HPA calculates a new replica count and patches the deployment to add more pods [15].

## Sources

[1] Horizontal Pod Autoscaler Watches a target metric and adjusts the ...  
    https://www.facebook.com/joyatrestech/posts/three-tools-one-question-how-do-you-size-and-scale-a-pod-correctlymost-engineers/1624386503025311
[2] Horizontal Pod Autoscaling in Kubernetes: 2026 Setup Guide  
    https://khimananda.com/blog/horizontal-pod-autoscaling-in-kubernetes
[3] Horizontal Pod Autoscaling (HPA) on Azure Kubernetes Service (AKS) - Azure Kubernetes Service | Microsoft Learn  
    https://learn.microsoft.com/en-in/azure/aks/horizontal-pod-autoscaler
[4] What is Kubernetes Horizontal Pod Autoscaler (HPA)?  
    https://komodor.com/learn/horizontal-pod-autoscaler
[5] How to Use Kubernetes Horizontal Pod Autoscaler? - GeeksforGeeks  
    https://www.geeksforgeeks.org/how-to-use-kubernetes-horizontal-pod-autoscaler
[6] Horizontal Pod Autoscaler | CloudBolt  
    https://www.cloudbolt.io/kubernetes-autoscaling/horizontal-pod-autoscaler
[7] Kubernetes HPA [Horizontal Pod Autoscaler] Guide  
    https://spacelift.io/blog/kubernetes-hpa-horizontal-pod-autoscaler
[8] HorizontalPodAutoscaler Walkthrough | Kubernetes  
    https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough
[9] Horizontal Pod Autoscaling | Kubernetes  
    https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale#how-does-a-horizontalpodautoscaler-work
[10] Taking Full Advantage of Horizontal Pod Autoscaler in Kubernetes (Continued) - Alibaba Cloud Community  
    https://www.alibabacloud.com/blog/taking-full-advantage-of-horizontal-pod-autoscaler-in-kubernetes-continued_595667
[11] Horizontal Pod AutoScaling in Kubernetes with Examples- Scaler Topics  
    https://www.scaler.com/topics/hpa-kubernetes
[12] Horizontal Pod Autoscaling | Kubernetes  
    https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale
[13] Medium  
    https://medium.com/@tejasudheerkumar/kubernetes-deep-dive-mastering-horizontal-pod-autoscaling-hpa-4f02bfdbd0ec
[14] Kubernetes Horizontal Pod Autoscaler (HPA)  
    https://www.perfectscale.io/blog/kubernetes-horizontal-pod-autoscaler-hpa
[15] How Kubernetes Horizontal Pod Autoscaler Really Works in 2026  
    https://www.youtube.com/watch?v=_TOUyblXlDo
[16] Kubernetes HPA: How Horizontal Pod Autoscaling Saves Cost  
    https://cast.ai/blog/what-is-kubernetes-hpa-and-how-can-it-help-you-save-on-the-cloud
[17] Kubernetes Horizontal Pod Autoscaler (HPA) Tutorial: Scale Pods Automatically - DEV Community  
    https://dev.to/devopsjobupdates/kubernetes-horizontal-pod-autoscaler-hpa-tutorial-scale-pods-automatically-4oai
[18] Scaling Applications in Kubernetes with Horizontal Pod Autoscaling: A Deep Dive - DEV Community  
    https://dev.to/rubixkube/scaling-applications-in-kubernetes-with-horizontal-pod-autoscaling-a-deep-dive-3c57
[19] Kubernetes Horizontal Pod Autoscaler (HPA)  
    https://www.perfectscale.io/blog/kubernetes-horizontal-pod-autoscaler-hpa
[20] Kubernetes Autoscaling - GeeksforGeeks  
    https://www.geeksforgeeks.org/devops/kubernetes-autoscaling
[21] HPA Kubernetes: A Practical Guide to Autoscaling  
    https://www.plural.sh/blog/hpa-kubernetes-guide
[22] Kubernetes Horizontal Pod Autoscaler (HPA)  
    http://www.perfectscale.io/blog/kubernetes-horizontal-pod-autoscaler-hpa
[23] Kubernetes Scaling Strategies - by Saurabh Dashora  
    https://newsletter.systemdesigncodex.com/p/kubernetes-scaling-strategies
[24] Kubernetes Horizontal Pod Autoscaling - How does it work?  
    https://appinventiv.com/blog/kubernetes-horizontal-pod-autoscaling
[25] Medium  
    https://blog.devops.dev/scaling-applications-automatically-with-kubernetes-horizontal-pod-autoscaler-cd258cf81ef8
[26] Kubernetes Autoscaling 101: Cluster Autoscaler, Horizontal Autoscaler, and Vertical Pod Autoscaler | CNCF  
    https://www.cncf.io/blog/2019/10/29/kubernetes-autoscaling-101-cluster-autoscaler-horizontal-autoscaler-and-vertical-pod-autoscaler
[27] Kubernetes HPA [Horizontal Pod Autoscaler] Guide | by Spacelift | Spacelift | Medium  
    https://medium.com/spacelift/kubernetes-hpa-horizontal-pod-autoscaler-guide-2942d34bb54a
[28] design-proposals-archive/autoscaling/horizontal-pod-autoscaler.md at main · kubernetes/design-proposals-archive · GitHub  
    https://github.com/kubernetes/design-proposals-archive/blob/main/autoscaling/horizontal-pod-autoscaler.md
[29] Chapter 2: Horizontal Autoscaling - Kubernetes Guides - Apptio  
    https://www.apptio.com/topics/kubernetes/autoscaling/horizontal

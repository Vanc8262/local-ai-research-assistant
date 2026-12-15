# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

The Kubernetes Horizontal Pod Autoscaler implements horizontal pod autoscaling as a control loop that runs intermittently rather than as a continuous process [1]. This controller periodically adjusts the desired scale of its target, such as a Deployment, to match observed metrics like average CPU utilization, average memory utilization, or custom metrics [1]. The interval for this operation is set by the --horizontal-pod-autoscaler-sync-period parameter, with a default interval of 15 seconds [1]. When the current load is lower than the target value, the autoscaler attempts to reduce the number of Pods to a configured minimum if the current count is above that limit [2]. Conversely, when the load exceeds the target, the autoscaler tries to increase the number of Pods up to a configured maximum [2]. The desired replica count is calculated by multiplying the ratio between the target value and the current value by the current number of pods [8]. To perform these calculations, the controller queries the Resource Metrics API for core metrics like CPU and memory, and the Custom Metrics API for application-specific metrics [11]. An HPA object defines the target workload via a ScaleTargetRef, sets limits using minReplicas and maxReplicas fields, and specifies the metrics to use for calculating the desired replica count [9]. The HPA can scale down only after a configurable timeframe has passed since the last scaling decision, preventing rapid oscillation [2]. In modern environments, the classic HPA is often used specifically for CPU- and memory-based scaling while other tools handle vertical resizing or node provisioning [5]. The HPA v3 API, available in Kubernetes 1.32+, introduces per-container resource policies to eliminate over-provisioning caused by pod-level calculations [6].

## Sources

[1] Horizontal Pod Autoscaling - Kubernetes  
    https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
[2] Horizontal Pod Autoscaler - Amazon EKS  
    http://docs.aws.amazon.com/eks/latest/userguide/horizontal-pod-autoscaler.html
[3] Horizontal Pod Autoscaling - Kubernetes  
    https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
[4] HorizontalPodAutoscaler Walkthrough | Kubernetes  
    https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/
[5] Kubernetes Autoscaling 2026: HPA, VPA, KEDA, and Karpenter in Concert  
    https://dev.to/saaro_net/kubernetes-autoscaling-2026-hpa-vpa-keda-and-karpenter-in-concert-16j4
[6] Step-by-Step Guide to Setting Up 2026 Horizontal Pod Autoscaling with ...  
    https://www.johal.in/step-by-step-guide-setting-2026-horizontal-pod-autoscaling-kubernetes
[7] Autoscaling  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Autoscaling
[8] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[9] design-proposals-archive/autoscaling/hpa-v2.md at main - GitHub  
    https://github.com/kubernetes/design-proposals-archive/blob/main/autoscaling/hpa-v2.md
[10] ReplicationController  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/core/replication-controller-v1/index
[11] stefanprodan/k8s-prom-hpa  
    https://github.com/stefanprodan/k8s-prom-hpa
[12] zealvora/certified-kubernetes-administrator  
    https://github.com/zealvora/certified-kubernetes-administrator
[13] HPA  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/HPA
[14] MySQL Cluster  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/MySQL_Cluster
[15] engineersurajsahani/book-management-crud-application-flutter-assignment-1-28-01-2026  
    https://github.com/engineersurajsahani/book-management-crud-application-flutter-assignment-1-28-01-2026

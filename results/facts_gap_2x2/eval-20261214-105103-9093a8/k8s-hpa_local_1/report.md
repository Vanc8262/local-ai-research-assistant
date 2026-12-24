# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

The Horizontal Pod Autoscaler decides how many replicas to run by calculating the desired replica count based on metrics that must decrease as the pod count increases. The autoscaler uses the maximum replica count across all defined metrics to determine the final number of pods. It calculates this by multiplying the ratio between the target value and the current value by the current number of pods. The spec defines an upper limit called maxReplicas which cannot be less than minReplicas. The autoscaler periodically queries the Resource Metrics API for core metrics like CPU and memory usage. It can also query the Custom Metrics API for application-specific metrics if available. Scaling up and down happens based on whether the observed metrics are above or below their respective targets [1][2][3].

## Sources

[1] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[2] stefanprodan/k8s-prom-hpa  
    https://github.com/stefanprodan/k8s-prom-hpa
[3] How to Use Kubernetes Horizontal Pod Autoscaler? - GeeksforGeeks  
    https://www.geeksforgeeks.org/how-to-use-kubernetes-horizontal-pod-autoscaler/
[4] ReplicationController  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/core/replication-controller-v1/index
[5] learnk8s/spring-boot-k8s-hpa  
    https://github.com/learnk8s/spring-boot-k8s-hpa
[6] What Is Kubernetes Horizontal Pod Autoscaler (HPA)?  
    https://granulate.io/blog/kubernetes-autoscaling-the-hpa/
[7] lfl06/cpu-thread-scaling-2026  
    https://github.com/lfl06/cpu-thread-scaling-2026
[8] liudong6/icemce2026-pde-solver-benchmark  
    https://github.com/liudong6/icemce2026-pde-solver-benchmark
[9] GuillermoW93/CKS-prep  
    https://github.com/GuillermoW93/CKS-prep

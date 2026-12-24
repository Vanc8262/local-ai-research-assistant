# How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

The Kubernetes Horizontal Pod Autoscaler (HPA) decides how many replicas to run by functioning as a control loop that automatically adjusts the number of pod replicas in a deployment, replica set, or stateful set to match real-time demand [1, 3, 5].

The decision-making process involves several key mechanisms:

* **Querying Metrics:** The HPA controller periodically queries metrics to observe resource usage [5]. It retrieves core metrics (such as CPU and memory usage) from the Resource Metrics API via the Metrics Server, and application-specific metrics from the Custom Metrics API (such as those exposed by Prometheus) [5].
* **Calculation Formula:** To determine the desired replica count, the HPA calculates the ratio between the target metric value and the current metric value, and multiplies it by the current number of pods [4]. Specifically, the formula used is:

  When multiple metrics are specified, the HPA evaluates them all and uses the maximum replica count calculated across those metrics [4].
* **Scaling Boundaries and Limits:** The calculated replica count is bound by configured constraints, such as the `minReplicas` and `maxReplicas` settings defined in the HPA specification [4]. It cannot scale past the upper limit defined by `maxReplicas` [4].
* **Behavioral Rules and Windows:** Scaling decisions are also governed by scaling policies and stabilization windows (configured under `behavior` with `scaleUp` and `scaleDown` rules) [1, 4, 7]. For instance, a stabilization window can look back at recommendations over a specific period (e.g., the highest recommendation over the last 300 seconds) to prevent rapid, erratic fluctuations in replica counts (flapping) during fluctuating loads [1]. If custom scaling rules are not explicitly set, Kubernetes applies default policies [1, 4].

## Sources

[1] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[2] What Is Kubernetes Horizontal Pod Autoscaler (HPA)?  
    https://granulate.io/blog/kubernetes-autoscaling-the-hpa/
[3] How to Use Kubernetes Horizontal Pod Autoscaler? - GeeksforGeeks  
    https://www.geeksforgeeks.org/how-to-use-kubernetes-horizontal-pod-autoscaler/
[4] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[5] stefanprodan/k8s-prom-hpa  
    https://github.com/stefanprodan/k8s-prom-hpa
[6] learnk8s/spring-boot-k8s-hpa  
    https://github.com/learnk8s/spring-boot-k8s-hpa
[7] HorizontalPodAutoscaler  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/autoscaling/horizontal-pod-autoscaler-v2/index
[8] ReplicationController  
    http://127.0.0.1:8090/content/devdocs_en_kubernetes_2026-10/core/replication-controller-v1/index

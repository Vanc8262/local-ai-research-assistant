# How does the circuit breaker pattern stop one failing service from bringing down the services that call it?

The circuit breaker design pattern is utilized to enhance system resilience and improve fault tolerance, especially in distributed systems [7], [6], [4]. It is employed to provide stability and prevent cascading failures [4], [6], [5].

The pattern acts as a proxy or intermediary for calls to external systems or services, which helps enhance system resilience [8]. The circuit breaker functions by monitoring service health and detecting failures dynamically [7]. When the number of failures reaches a specific maximum failure count or when the error percentage exceeds a defined threshold, the circuit-breaker transitions from the closed state to the open state [1], [4], [6].

Once the circuit breaker is open, it immediately stops all requests made against that circuit-breaker, which is described as short-circuiting [1]. This behavior prevents the system from making futile calls to a failing service [8], which conserves system resources and can aid the failing service in recovering [8], [6].

This mechanism prevents the failure behavior from affecting all users, which ensures that only those using functionality dependent on the problematic service are impacted [4]. Furthermore, the service can degrade gracefully rather than failing catastrophically if its dependencies are unstable [6].

## Sources

[1] CIRCUIT BREAKER IN SYSTEMS BASED ON MICROSERVICES ARCHITECTURE  
    https://doi.org/10.20998/2522-9052.2018.4.13
[2] Circuit Breakers, Discovery, and API Gateways in Microservices  
    http://arxiv.org/abs/1609.05830
[3] endisha/resilient-client  
    https://github.com/endisha/resilient-client
[4] Monix 3.4.0 - monix.catnap  
    http://monix.io/api/current/monix/catnap/index.html
[5] diegohce/ballbreaker  
    https://github.com/diegohce/ballbreaker
[6] Circuit Breaker Pattern  
    https://www.codereliant.io/circuit-breaker-pattern/
[7] Circuit breaker design pattern  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Circuit_breaker_design_pattern
[8] alyssondrews/circuitbreaker-101  
    https://github.com/alyssondrews/circuitbreaker-101
[9] alfar-kaleel/SpringBootCircuitBreakerPattern  
    https://github.com/alfar-kaleel/SpringBootCircuitBreakerPattern

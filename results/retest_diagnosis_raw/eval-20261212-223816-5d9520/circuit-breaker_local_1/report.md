# How does the circuit breaker pattern stop one failing service from bringing down the services that call it?

The circuit breaker pattern is a design pattern used to prevent cascading failures by guarding calls directed toward a target service [1]. It helps prevent cascading failures in distributed systems by providing a robust mechanism to gracefully handle service degradation [2]. When a microservice experiences failures, the circuit breaker pattern detects these faults and transitions between three states: closed, open, and half-open [5].

The circuit breaker acts as a proxy or intermediary for calls to external systems or services [7]. If a service experiences frequent failures, the circuit breaker "trips" or "opens," pausing all requests to the problematic service for a predefined time [7]. This transition occurs when the error percentage exceeds a certain threshold, causing the circuit-breaker to transition from closed to open [4]. While the circuit is open, it short-circuits all requests made against that circuit-breaker [4].

By pausing requests to a failing service, this behavior prevents the system from making futile calls [7]. This action prevents additional strain on the troubled service [5], conserves system resources [7], and can potentially aid the failing service in recovering [7]. The pattern is used to detect and prevent cascading request failures due to issues such as timeouts, unavailability, or slow network connectivity [8].

## Sources

[1] From the decorator pattern to circuit breakers in microservices  
    https://doi.org/10.1145/3167132.3167427
[2] diegohce/ballbreaker  
    https://github.com/diegohce/ballbreaker
[3] Circuit Breakers, Discovery, and API Gateways in Microservices  
    http://arxiv.org/abs/1609.05830
[4] CIRCUIT BREAKER IN SYSTEMS BASED ON MICROSERVICES ARCHITECTURE  
    https://doi.org/10.20998/2522-9052.2018.4.13
[5] Circuit Breaker  
    https://doi.org/10.38124/ijisrt/ijisrt24jul1499
[6] lanimall/sag-microservice-demo  
    https://github.com/lanimall/sag-microservice-demo
[7] alyssondrews/circuitbreaker-101  
    https://github.com/alyssondrews/circuitbreaker-101
[8] endisha/resilient-client  
    https://github.com/endisha/resilient-client
[9] alfar-kaleel/SpringBootCircuitBreakerPattern  
    https://github.com/alfar-kaleel/SpringBootCircuitBreakerPattern
[10] KronusRodion/cbreaker  
    https://github.com/KronusRodion/cbreaker

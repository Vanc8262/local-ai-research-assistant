# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

Gradient boosting (GB) builds an ensemble model sequentially by adding weak prediction models, which are typically simple decision trees, to form a strong predictor [3]. This process is an ensemble learning technique where models are added sequentially to form a strong predictor [5]. Each new model is trained to fix the mistakes made by the previous models [5]. The model is constructed step by step, which is called additive modeling [5].

The construction of a gradient boosting ensemble involves these steps:
1. The first model starts with an initial prediction, which for regression is the mean of the target values [6].
2. Residual computations are performed, where residuals represent what the first model failed to learn [6].
3. A shallow decision tree is trained on the residuals [6].
4. The overall model is updated [6].
5. Each successive tree learns to predict the residual errors that were made by the current ensemble [6].

Gradient boosting manages the bias and variance tradeoff by using simple models, called weak learners, that have low variance, and combining many of them sequentially to reduce bias [5]. Gradient boosting is a machine learning technique based on boosting in a functional space, where the target is pseudo-residuals instead of residuals in traditional boosting [3]. Each subsequent function ($F_{m+1}$) attempts to correct the errors of its predecessor ($F_m$) [4].

A random forest is mentioned as an implementation where a classifier is built from scratch, including a custom decision tree and evaluation using Out-of-Bag (OOB) and test error rates [1]. The sources do not provide a detailed description of how random forest constructs its ensemble compared to gradient boosting, but one source notes that using a random forest allows the creation of class weights, which has been useful in unbalanced data sets [8].

## Sources

[1] kshitij12345678/Random-Forest-and-Gradient-Boosting-Implementation-for-Classification-Tasks  
    https://github.com/kshitij12345678/Random-Forest-and-Gradient-Boosting-Implementation-for-Classification-Tasks
[2] Understanding gradient boosting  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/335859/understanding-gradient-boosting
[3] Gradient boosting  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Gradient_boosting
[4] rmarlon308/Gradient-Boosting-Implementation  
    https://github.com/rmarlon308/Gradient-Boosting-Implementation
[5] AmirPasha25/gradient-boosting  
    https://github.com/AmirPasha25/gradient-boosting
[6] vasugoyal-py/Gradient-Boosting-Regressor-built-from-scratch  
    https://github.com/vasugoyal-py/Gradient-Boosting-Regressor-built-from-scratch
[7] kaviyadharshini2805/ml-gradient-boosting  
    https://github.com/kaviyadharshini2805/ml-gradient-boosting
[8] Gradient boosting decision tree implementation  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/171895/gradient-boosting-decision-tree-implementation

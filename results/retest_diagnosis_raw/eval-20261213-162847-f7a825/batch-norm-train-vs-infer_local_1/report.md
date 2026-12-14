# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

Batch Normalization (BN) is a method that improves learning in neural networks by normalizing the distribution of each input feature in each layer across each minibatch to N(0, 1) [8].

During training, BN uses mini-batch statistics to normalize activations, which introduces dependence between mini-batch elements [1]. In BN, the mean and standard deviation are calculated feature-wise across the instances in the batch, and each instance is normalized using these feature-wise statistics [2]. The goal is that BN can mitigate the problem of internal covariate shift, where the changing distribution of the inputs of each layer affects the learning rate of the network [3].

When the network has been trained, the normalization uses the population statistics instead of the mini-batch statistics [8]. The normalization performed post-training is given by the equation $\hat{x} = \frac{x - E[x]}{ \sqrt{Var[x] + \epsilon}}$ [8].

## Sources

[1] Filter Response Normalization Layer: Eliminating Batch Dependence in the Training of Deep Neural Networks  
    https://doi.org/10.1109/cvpr42600.2020.01125
[2] Batch Normalization vs Layer Normalization  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/126476/batch-normalization-vs-layer-normalization
[3] questions/tagged/batch-normalization_page=3  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/tagged/batch-normalization_page%3D3
[4] Extended Batch Normalization  
    http://arxiv.org/abs/2003.05569v1
[5] Micro-Batch Training with Batch-Channel Normalization and Weight Standardization  
    https://huggingface.co/papers/1903.10520
[6] Batch normalization - how to compute mean and standard deviation  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/260254/batch-normalization-how-to-compute-mean-and-standard-deviation
[7] Micro-Batch Training with Batch-Channel Normalization and Weight Standardization  
    http://arxiv.org/abs/1903.10520v2
[8] Highest Voted 'batch-normalization' Questions  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/tagged/batch-normalization

# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

Batch normalization (BN) centers and normalizes the feature maps [1], [2209.14778]. It normalizes the layer inputs [2] and normalizes the features of an input image using the statistics of a batch of images [3].

During training, BN uses mini-batch statistics to normalize the activations, which introduces a dependence between mini-batch elements [4]. The method performs the normalization for each training mini-batch [2]. BN addresses the phenomenon of internal covariate shift by normalizing layer inputs [2]. Theoretically, BN is an unsupervised learning technique that adapts the geometry of a deep neural network's (DN) spline partition to match the data, independent of the DN's weights or gradient-based learning [1]. This adaptation provides a "smart initialization" that boosts the performance of DN learning [1]. Furthermore, the variation of BN statistics between mini-batches introduces a dropout-like random perturbation to the partition boundaries and the decision boundary for classification problems [1].

BN provides a "smart initialization" that boosts the performance of DN learning [1]. In the context of spiking neural networks (SNNs), a training-inference-decoupled re-parameterization technique can fold the trained MPBN into the firing threshold, ensuring that MPBN does not introduce any extra time burden during inference [7].

## Sources

[1] Batch Normalization Explained  
    http://arxiv.org/abs/2209.14778
[2] Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift  
    https://huggingface.co/papers/1502.03167
[3] Instance Enhancement Batch Normalization: An Adaptive Regulator of Batch Noise  
    https://doi.org/10.1609/aaai.v34i04.5917
[4] Filter Response Normalization Layer: Eliminating Batch Dependence in the Training of Deep Neural Networks  
    https://doi.org/10.1109/cvpr42600.2020.01125
[5] Recurrent Batch Normalization  
    http://arxiv.org/abs/1603.09025v5
[6] LieBN: Batch Normalization over Lie Groups  
    http://arxiv.org/abs/2607.08783v3
[7] Membrane Potential Batch Normalization for Spiking Neural Networks  
    https://huggingface.co/papers/2308.08359
[8] Online Normalization for Training Neural Networks  
    http://arxiv.org/abs/1905.05894v3

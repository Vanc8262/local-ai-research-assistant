# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

Batch normalization is a technique used in neural networks to stabilize and accelerate training by standardizing the inputs to a layer [12], [22].

### What Batch Normalization Does to Layer Inputs
For each feature in a layer's input, batch normalization performs a standardized sequence of operations:
1. **Computation of Statistics:** It computes the mean and variance of the inputs [1, 5].
2. **Normalization:** It normalizes the inputs by subtracting the mean and dividing by the square root of the variance (plus a small constant $\epsilon$ for numerical stability), ensuring the inputs have a mean of zero and a variance of one [1, 5].
3. **Scaling and Shifting:** To prevent the strict zero-mean and unit-variance constraint from limiting the network's representational capacity, it introduces two learnable parameters per feature: a scale parameter ($\gamma$, gamma) and a shift parameter ($\beta$, beta) [1][2]. The final output is computed as $\gamma \times \text{normalized\_value} + \beta$, allowing the network to adapt or even undo the normalization if it benefits performance [1, 2].

### How it Behaves Differently at Training Time vs. Inference Time
Batch normalization exhibits a crucial dual behavior, operating differently during training and inference [1, 8, 17]:

* **During Training:**
  - The layer calculates the mean and variance dynamically from the current mini-batch of data [2, 13].
  - Simultaneously, it updates running estimates (exponential moving averages) of the population mean and variance across all training batches (using a tracked momentum value) [2, 3, 20].
  - Computing statistics per batch introduces a slight amount of regularization because each sample's normalization is influenced by its batch-mates [13].

* **During Inference:**
  - Predictions are often made on single inputs or small batches where calculating batch statistics would result in a meaningless variance of zero, and where the output should ideally be deterministic rather than dependent on other concurrent inputs [3, 9, 10].
  - To solve this, batch normalization stops computing fresh batch statistics and instead uses the fixed, pre-computed running statistics (moving averages) accumulated during training [2, 3, 4].
  - This transforms the layer into a simple, deterministic linear/affine transformation, ensuring stable and consistent predictions regardless of batch size [3, 4, 8].

## Sources

[1] Batch Normalization and Dropout - Complete Guide | AI Wiki  
    https://artificial-intelligence-wiki.com/ai-for-beginners/neural-networks-and-deep-learning/batch-normalization-and-dropout
[2] Batch Normalization Methods in Machine Learning | AI Wiki  
    https://artificial-intelligence-wiki.com/machine-learning/neural-networks-and-deep-learning/batch-normalization-methods
[3] Batch Normalization: Theory and Practice | Grasp  
    https://paths.grasp.study/modules/ffd66abf-7a34-472a-8aeb-f9d2abc9276f/lessons/378028a5-f559-429a-b31d-cfd17392898f
[4] Batch Normalization — Neural Networks · Fermi  
    https://fermi.ai/wiki/batch-normalization
[5] Brainforge | Batch Normalization  
    https://brainforge.ai/glossary/batch-normalization
[6] Batch Normalization in Neural Networks | Deep Learning basics  
    https://www.youtube.com/watch?v=XGmvEkifoyc
[7] What is Batch Normalization and Why is it Important? - ML Digest  
    https://ml-digest.com/batch-normalization
[8] Batch Normalization | Glossary by DATAFOREST  
    https://dataforest.ai/glossary/batch-normalization
[9] Batch vs Layer Normalization: Key Differences  
    https://diffstudy.com/batch-vs-layer-normalization
[10] AI: Deep Learning & batch normalization - HarfangLab  
    https://harfanglab.io/insidethelab/normalisation-batch-data
[11] ML Interview Q Series: Accelerating and Stabilizing Deep Network Training with Batch Normalization.  
    https://www.rohan-paul.com/p/ml-interview-q-series-accelerating
[12] Batch Normalization Makes Neural Networks Faster - Artificial Intelligence +  
    https://www.aiplusinfo.com/how-batch-normalization-can-make-neural-networks-faster
[13] Batch Normalization vs Layer Normalization | TensorTonic  
    https://www.tensortonic.com/ml-math/optimization/batch-normalization
[14] Batch Normalization in Deep Learning | Abhik Sarkar  
    https://abhik.ai/concepts/deep-learning/batch-normalization
[15] How Does Batch Normalization Work in Neural Networks?  
    https://eureka.patsnap.com/article/how-does-batch-normalization-work-in-neural-networks
[16] tf.keras.layers.BatchNormalization  |  TensorFlow v2.21.0  
    https://www.tensorflow.org/api_docs/python/tf/keras/layers/BatchNormalization
[17] Medium  
    https://medium.com/deep-learning-journal/batch-normalization-the-training-stabilizer-that-changed-deep-learning-f234be911dfe
[18] Batch Size and Batch Normalization in Neural Networks and Deep Learning with Keras and TensorFlow  
    https://www.youtube.com/watch?v=u-L72NbWPBo
[19] Batch Normalization vs Layer Normalization  
    https://outcomeschool.com/blog/batch-normalization-vs-layer-normalization
[20] What Is Batch Normalization in Deep Learning | AI Insights  
    https://ai.growthgear.com.au/deep-learning/what-is-batch-normalization-in-deep-learning
[21] Batch Normalization in Deep Learning | Abhik Sarkar  
    https://www.abhik.ai/concepts/deep-learning/batch-normalization?learning=training&returnConcept=batch-vs-layer-norm
[22] Batch Normalization: Stabilizing Neural Network Training  
    https://www.ml4devs.com/what-is/batch-normalization
[23] PyTorch Batch Normalization  
    http://pythonguides.com/pytorch-batch-normalization
[24] Batch Normalization In Deep Learning - GeeksforGeeks  
    https://www.geeksforgeeks.org/deep-learning/batch-normalization-in-deep-learning-2
[25] Pytorch Tutorial: BatchNorm vs LayerNorm  
    https://www.youtube.com/watch?v=cNt7UvuwDTY

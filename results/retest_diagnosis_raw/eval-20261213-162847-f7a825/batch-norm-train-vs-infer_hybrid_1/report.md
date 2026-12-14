# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

### What Batch Normalization Does to Layer Inputs

Batch normalization standardizes each feature of a neural network layer's inputs [2]. Specifically, it takes the inputs and performs the following operations:
1. **Normalization:** It centers and scales the inputs using a mean and variance [2], [6].
2. **Scale and Shift (Affine Transformation):** After normalization, it applies learned scale ($\gamma$) and shift ($\beta$) parameters to give the network the capacity to represent transformations of the data [1], [2], [10].

### Behavior Differences Between Training and Inference Time

#### 1. Training Time Behavior
* **Batch Statistics:** The layer computes the mean and variance directly from the current mini-batch of data [3], [10].
* **Updating Running Averages:** While normalizing the current batch, the layer continuously updates stored running statistics (such as the running mean and running variance) using exponential moving averages (collected across batches seen during training) [7], [8].
* **Regularization and Randomness:** Because the statistics are calculated per mini-batch, the exact normalization applied to a sample depends on the other samples present in that same batch [3]. This introduces a mild form of randomness into the network's behavior—similar to dropout—which can act as a regularizer [3].
* **Backpropagation:** Gradients are passed through the normalization operations to allow for backpropagation [3].

#### 2. Inference (Evaluation/Testing) Time Behavior
* **Stored Running Statistics:** Instead of computing statistics from the current input batch, inference mode uses the accumulated running means and variances (population statistics) gathered during training [3], [5], [9].
* **Deterministic Outputs:** Because it relies on fixed running statistics rather than changing batch data, a specific input will always produce the exact same, deterministic output [3], [9].
* **Single-Sample Support:** Since it does not rely on mini-batch statistics, inference mode allows the network to process single samples (batch size of 1) or arbitrary batch sizes without inconsistency [3], [9].
* **No Updates:** The running statistics are frozen and no longer updated during inference [3].

## Sources

[1] 03-ai-academy-deep-learning-foundations/chapters/chapter-08-optimization/section-07-batch-normalization.md at main · kkting2/03-ai-academy-deep-learning-foundations · GitHub  
    https://github.com/donaldmorry/03-ai-academy-deep-learning-foundations/blob/main/chapters/chapter-08-optimization/section-07-batch-normalization.md
[2] Batch Normalization: Equations, Train vs Inference — CASRAI  
    https://casrai.org/guides/batch-normalization
[3] Batch Normalization Techniques - Complete Guide | AI Wiki  
    https://artificial-intelligence-wiki.com/ai-tutorials/building-neural-networks/batch-normalization-techniques
[4] Batch Normalization: How It Works in Deep Learning Model Training  
    https://emergent.sh/glossary/batch-normalization
[5] Batch Normalization — Neural Networks · Fermi  
    https://fermi.ai/wiki/batch-normalization
[6] Deep Deterministic Policy Gradient implementation - #15 by lubiluk - reinforcement-learning - PyTorch Forums  
    https://discuss.pytorch.org/t/deep-deterministic-policy-gradient-implementation/91702/15
[7] BatchNormalization layer  
    https://keras.io/2/api/layers/normalization_layers/batch_normalization
[8] Batch Normalization in Deep Learning | Ultralytics  
    https://www.ultralytics.com/glossary/batch-normalization
[9] Medium  
    https://medium.com/deep-learning-journal/batch-normalization-the-training-stabilizer-that-changed-deep-learning-f234be911dfe
[10] Batch Normalization in Deep Learning: Formula & Benefits  
    https://www.gyansetu.in/deep-learning/batch-normalization-in-deep-learning

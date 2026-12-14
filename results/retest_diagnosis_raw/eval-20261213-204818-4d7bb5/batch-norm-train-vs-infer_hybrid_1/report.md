# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

### What Batch Normalization Does to Layer Inputs

Batch normalization (BatchNorm) standardizes each feature (or channel) of a neural network layer's inputs using a two-step process:

1. **Standardization:** It subtracts the mean and divides by the square root of the variance (plus a small constant $\epsilon$ for numerical stability) to normalize the inputs [1, 3].
2. **Scale and Shift:** It applies a learned scaling factor ($\gamma$) and a learned shift ($\beta$), both of which are trainable parameters [1, 3]. This allows the network to adaptively rescale the normalized inputs or completely undo the normalization if it is unhelpful [1, 3].

### How it Behaves Differently at Training Time vs. Inference Time

Batch normalization behaves fundamentally differently depending on whether the network is in training mode or inference mode [1, 10]:

* **Training Time (Stochastic):**
  * The layer computes the mean and variance directly from the **current mini-batch** of inputs [1, 5, 8].
  * Because the statistics depend on the specific examples present in the mini-batch, it introduces a mild, stochastic noise that acts as a regularizer [7].
  * During the forward pass, the layer also updates stored non-trainable tracking variables—specifically, **running averages** (or moving averages) of the mean and variance—using the statistics of the current batch [1, 4, 8].

* **Inference Time (Deterministic):**
  * The layer stops using mini-batch statistics because relying on a single input or a very small batch at test time would make predictions unstable [3, 5].
  * Instead, it replaces the batch mean and variance with the **stored running/population statistics** (moving averages) accumulated during training [3, 5, 10].
  * This ensures that the network's behavior is deterministic, consistent, and dependent only on the individual input rather than its batch-mates [4, 6, 10].

## Sources

[1] Batch Normalization: Equations, Train vs Inference — CASRAI  
    https://casrai.org/guides/batch-normalization
[2] Batch Normalization: Equations, Train vs Inference — CASRAI  
    https://casrai.org/guides/batch-normalization
[3] Brainforge | Batch Normalization  
    https://brainforge.ai/glossary/batch-normalization
[4] Batch Normalization | Glossary by DATAFOREST  
    https://dataforest.ai/glossary/batch-normalization
[5] Deep Learning — Concepts & Research | Machinoai  
    https://www.machinoai.in/concepts/deep-learning?page=19
[6] How Does Batch Normalization Work in Neural Networks?  
    https://eureka.patsnap.com/article/how-does-batch-normalization-work-in-neural-networks
[7] Batch Normalization vs Internal Covariate Shift - ML Journey  
    https://mljourney.com/batch-normalization-vs-internal-covariate-shift
[8] BatchNormalization layer  
    https://keras.io/2/api/layers/normalization_layers/batch_normalization
[9] Layer that normalizes its inputs. — layer_batch_normalization • keras3  
    https://keras3.posit.co/reference/layer_batch_normalization.html
[10] Batch vs Layer Normalization: Key Differences  
    https://diffstudy.com/batch-vs-layer-normalization

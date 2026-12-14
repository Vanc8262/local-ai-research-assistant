# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

### How Gradient Boosting Builds an Ensemble

Gradient Boosting builds an ensemble of decision trees **sequentially**, rather than all at once [1], [5]. The process works through additive corrections stage by stage [5]:
1. **Initial Prediction:** The algorithm starts with an initial baseline prediction for the model [10].
2. **Targeting Residuals:** Each new tree is trained specifically on the negative gradient of the loss function (which represents the pseudo-residuals or errors) with respect to the current model's predictions [1]. Essentially, each successive tree is built to correct the specific mistakes or residual errors left behind by the preceding ensemble [1], [3], [7].
3. **Ensemble Update:** The new tree ($h_m(x)$) is scaled by a learning rate ($\eta$, also known as shrinkage) and added to the cumulative model update [1]:
   $$\hat{f}_m(x) = \hat{f}_{m-1}(x) + \eta \cdot h_m(x)$$
4. **Flexibility:** Because this framework relies on differentiable loss functions, it can be adapted to optimize various objectives, such as squared error for regression, log-loss for classification, or absolute error for robust regression [2]. Gradient boosting typically employs shallow trees (depth 3 to 6) combined with a small learning rate to prevent rapid overfitting [1].

### How Gradient Boosting Differs from Random Forest

While both methods construct powerful ensembles using decision trees [5], they differ fundamentally in their training strategies, tree depths, and statistical tendencies [5]:

* **Ensemble Strategy (Bagging vs. Boosting):**
  * *Random Forest* uses **bagging** (Bootstrap Aggregating) and averaging [5], [10]. It trains numerous decision trees independently and in parallel, combining their outputs via averaging (for regression) or a majority vote/voting (for classification) [5], [8], [10].
  * *Gradient Boosting* uses **boosting** [5], [10]. It builds trees sequentially, where each new tree depends on the previous stages and is explicitly trained to fix prior errors [5], [10]. The final prediction is formulated as an additive weighted sum of all tree outputs [4], [8].

* **Tree Characteristics and Size:**
  * *Random Forest* trees are often grown much deeper [4], [5].
  * *Gradient Boosting* relies heavily on shallow trees (typically depths of 3 to 6) paired with a low learning rate [1].

* **Bias-Variance Trade-off & Statistical Tendency:**
  * *Random Forest* primarily focuses on **reducing variance** by averaging diverse trees, making it less prone to overfitting and relatively easy to tune [3], [4], [5], [6], [10].
  * *Gradient Boosting* primarily targets **reducing bias and underfitting** by fitting the ensemble closer to the data stage by stage [4], [5], [10]. However, because of its sequential error-amplification nature, early trees can overfit influential points, and adding too many trees with a high learning rate or deep structures can severely increase variance and hurt performance [1], [5].

* **Training & Operational Trade-offs:**
  * *Random Forest* models are faster to train, easily parallelized across independent trees, and require less careful hyperparameter tuning [6], [9], [10].
  * *Gradient Boosting* is slower to train sequentially, can create more complex models, is more sensitive to noise and outliers, and demands much more careful tuning of hyperparameters like tree depth and learning rate [1], [6], [9], [10].

## Sources

[1] Random Forest vs. Gradient Boosting | MetricGate  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting
[2] https://metricgate.com/blogs/random-forest-vs-gradient-boosting.html  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting.html
[3] Gradient Boosting Guide: Math, Algorithms, and Python | LDS  
    https://letsdatascience.com/blog/gradient-boosting-the-definitive-guide-to-boosting-weak-learners
[4] What Is Random Forest and Why Does It Matter? | NVIDIA Glossary  
    https://www.nvidia.com/en-us/glossary/data-science/random-forest
[5] Random Forest vs Gradient Boosting | Machinoai  
    https://www.machinoai.in/concepts/machine-learning/random-forest-vs-gradient-boosting
[6] Medium  
    https://medium.com/@dicee/gradient-boosting-vs-random-forests-a-comparison-of-ensemble-learning-methods-3b3aa2c015f7
[7] Decision Trees and Random Forests: How and When to Use Them  
    https://pristren.com/blog/decision-trees-random-forests-explained
[8] Medium  
    https://medium.com/@nitishkundu1993/random-forests-vs-gradient-boosting-an-overview-of-key-differences-and-when-to-use-each-method-1dab19fcc283
[9] Random Forest vs Gradient Boosting Algorithm  
    https://www.tutorialspoint.com/article/random-forest-vs-gradient-boosting-algorithm
[10] Gradient Boosting Classifier Explained with Python: - DEV Community  
    https://dev.to/rudra_prasadpanigrahi_34/gradient-boosting-classifier-explained-with-python-59ai

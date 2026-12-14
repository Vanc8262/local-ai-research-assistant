# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

### How Gradient Boosting Builds an Ensemble of Decision Trees

Gradient Boosting constructs an ensemble of decision trees **sequentially** (stage-by-stage) rather than all at once [1, 5, 8]. The process works through the following mechanisms:

1. **Iterative Correction of Errors:** The algorithm starts with an initial simple model (such as the mean of the target variable) and iteratively adds new trees [6]. Each new tree is trained specifically to predict and correct the residual errors—or more generally, the negative gradient of the loss function—left behind by the current ensemble of all previous trees [1, 2, 6].
2. **Mathematical Optimization:** By fitting each new tree to the pseudo-residuals, the model minimizes a chosen differentiable loss function (such as squared error for regression or log-loss for classification) using a gradient descent-like framework [1, 4, 6].
3. **Shrinkage and Tree Depth:** Gradient boosting typically employs shallow trees (often restricted to a depth of 3 to 6) combined with a small learning rate (shrinkage, denoted as $\eta$) [1, 4]. The final prediction is updated by scaling the new tree's output by the learning rate before adding it to the cumulative model sum ($\hat{f}_m(x) = \hat{f}_{m-1}(x) + \eta \cdot h_m(x)$) [1, 4].

### How Gradient Boosting Differs from a Random Forest

While both methods utilize decision trees as base learners, their fundamental training strategies, operational architectures, and statistical behaviors are starkly different [5, 8]:

* **Training Strategy (Bagging vs. Boosting):**
  * *Random Forest* uses a **bagging (bootstrap aggregating)** approach, constructing hundreds of deep decision trees **independently and in parallel** [2, 3, 5, 7]. Each tree is trained on a random bootstrap sample of the data and a random subset of features [3, 7].
  * *Gradient Boosting* uses a **boosting (additive corrections)** approach, building trees **sequentially** where each successive tree depends on the performance and errors of the prior trees [1, 5, 6].
* **Prediction Combination:**
  * *Random Forest* combines its independently trained trees at the very end by averaging their predictions (for regression) or taking a majority vote (for classification) [3, 5, 7].
  * *Gradient Boosting* forms predictions by accumulating sequential corrections, adding each new scaled tree's output to the evolving model's running sum [1, 4, 5].
* **Tree Depth and Complexity:**
  * *Gradient Boosting* relies on shallow trees combined with a learning rate, as deep trees paired with a high learning rate will cause the model to overfit rapidly [1, 4, 5].
* **Statistical Tendencies and Sensitivity:**
  * *Random Forest* is primarily designed to **reduce variance**, making it robust, less prone to overfitting, and easy to use out-of-the-box with minimal hyperparameter tuning [2, 3, 5, 7].
  * *Gradient Boosting* is designed to **reduce underfitting and errors stage-by-stage**, often achieving superior predictive accuracy on tabular data when properly tuned [5, 7]. However, its sequential nature makes it far more sensitive to noise, outliers (which early trees can overfit and subsequent trees amplify), and poor hyperparameter choices (such as setting the learning rate or number of trees too high) [1, 3, 4, 9].
* **Computational Parallelization:**
  * Because Random Forest trees are grown independently, training can be easily and heavily parallelized [7, 9].
  * Because Gradient Boosting trees depend strictly on the residual errors of preceding trees, the sequential training process is harder to parallelize in the same manner [9].

## Sources

[1] Random Forest vs. Gradient Boosting | MetricGate  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting
[2] Gradient Boosting Guide: Math, Algorithms, and Python | LDS  
    https://www.letsdatascience.com/blog/gradient-boosting-the-definitive-guide-to-boosting-weak-learners
[3] Gradient Boosting vs Random Forest - GeeksforGeeks  
    https://www.geeksforgeeks.org/machine-learning/gradient-boosting-vs-random-forest
[4] https://metricgate.com/blogs/random-forest-vs-gradient-boosting.html  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting.html
[5] Random Forest vs Gradient Boosting | Machinoai  
    https://www.machinoai.in/concepts/machine-learning/random-forest-vs-gradient-boosting
[6] Boosted Trees: Gradient Boosting Algorithm & Implementation - Interactive  
    https://mbrenndoerfer.com/writing/boosted-trees-gradient-boosting-complete-guide-algorithm-implementation-scikit-learn
[7] Trees and Ensembles — Why Gradient Boosting Still Wins...  
    https://pratikdhanave.com/blog/posts/mlfp-04-trees-and-ensembles.html
[8] Structure of Random Forests & Boosted Trees  
    https://apxml.com/courses/data-structures-algorithms-ml/chapter-2-trees-for-ml/tree-ensembles-structure
[9] Structure of Random Forests & Boosted Trees  
    https://apxml.com/courses/data-structures-algorithms-ml/chapter-2-trees-for-ml/tree-ensembles-structure
[10] Random Forest vs Gradient Boosting - Zerve AI  
    https://www.zerve.ai/blog/random-forest-vs-gradient-boosting

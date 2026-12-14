# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

### How Gradient Boosting Builds an Ensemble of Decision Trees

Gradient Boosting builds its ensemble of decision trees **sequentially** (one after another), rather than independently [1, 7]. The process works through the following mechanisms:

* **Targeting Residual Errors:** Each new decision tree in the ensemble is trained to fit the negative gradient of the loss function with respect to the current model's predictions [3, 7]. In simpler terms, every new tree is specifically designed to correct the residual errors (the differences between the actual and predicted values) left behind by the sequence of trees built so far [2, 3, 7].
* **Tree Depth and Shrinkage:** Gradient boosting typically employs **shallow trees** (often limited to a depth of 3 to 6) [1, 3, 9]. Because each tree is weak and underfits slightly on its own, the algorithm uses a small learning rate (or shrinkage factor, typically between 0.01 and 0.1) to scale the contribution of each new tree [1, 3].
* **Additive Combination:** The final prediction is formulated as a weighted sum (or cumulative summation) of the predictions across all the sequential trees in the boosting stages [14, 20, 21].

### How Gradient Boosting Differs from a Random Forest

While both algorithms construct ensembles out of decision trees, they diverge fundamentally in their construction, training mechanics, and bias-variance optimization strategies [11, 13, 18]:

#### 1. Tree Construction (Sequential vs. Parallel)
* **Gradient Boosting:** Builds trees **sequentially**; because every subsequent tree relies directly on the residual errors of the previous ensemble, the trees cannot be trained independently or in parallel [1, 6, 20].
* **Random Forest:** Builds multiple decision trees **independently and in parallel** using bagging (Bootstrap Aggregating) [1, 2, 8]. Each tree is trained on a random bootstrap sample of the training data and a random subset of features [1, 2, 15].

#### 2. Tree Depth and Structure
* **Gradient Boosting:** Relies on **shallow, weaker trees** (e.g., depths of 3–6) because deep trees combined with high learning rates will cause the model to overfit rapidly [1, 3, 9].
* **Random Forest:** Grows **deep, unpruned trees** (max depth is often left unrestricted) that individually have low bias and high variance [4, 16].

#### 3. Bias-Variance Tradeoff and Error Reduction
* **Gradient Boosting:** Focuses primarily on **reducing bias** through targeted error correction via gradient descent [1, 7, 21]. However, it carries a higher risk of variance and overfitting if hyperparameters like the learning rate and number of estimators are not carefully regularized [1, 2, 19].
* **Random Forest:** Focuses primarily on **reducing variance** [1, 4, 11]. By averaging predictions from multiple uncorrelated, overfitted deep trees (via majority voting for classification or averaging for regression), it smooths out errors without increasing bias [1, 2, 4, 16].

#### 4. Sensitivity to Adding More Trees
* **Gradient Boosting:** Adding too many trees can hurt performance and lead to overfitting if the learning rate is unoptimized, meaning the tree count (`n_estimators`) must be carefully tuned [1, 3, 4].
* **Random Forest:** Adding more trees to a random forest does not cause it to overfitting; as the forest grows, its generalization error converges to a stable limit [4].

## Sources

[1] Random Forest vs. Gradient Boosting | MetricGate  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting
[2] Gradient Boosting vs Random Forest - GeeksforGeeks  
    https://www.geeksforgeeks.org/machine-learning/gradient-boosting-vs-random-forest
[3] Random Forest vs. Gradient Boosting | MetricGate  
    https://metricgate.com/blogs/random-forest-vs-gradient-boosting
[4] What is gradient boosting? How GBMs and boosted trees work  
    https://telnyx.com/learn-ai/gradient-boosting-machines
[5] Boosted Trees: Gradient Boosting Algorithm & Implementation - Interactive  
    https://mbrenndoerfer.com/writing/boosted-trees-gradient-boosting-complete-guide-algorithm-implementation-scikit-learn
[6] Structure of Random Forests & Boosted Trees  
    https://apxml.com/courses/data-structures-algorithms-ml/chapter-2-trees-for-ml/tree-ensembles-structure
[7] Random Forest vs Gradient Boosting: How to Choose | AI Insights  
    https://ai.growthgear.com.au/machine-learning/random-forest-vs-gradient-boosting-guide
[8] Difference Between Random Forest and XGBoost - GeeksforGeeks  
    https://www.geeksforgeeks.org/machine-learning/difference-between-random-forest-vs-xgboost
[9] Battle of the Ensemble - Random Forest vs Gradient Boosting | Towards Data Science  
    https://towardsdatascience.com/battle-of-the-ensemble-random-forest-vs-gradient-boosting-6fbfed14cb7
[10] Random Forest vs Gradient Boosting Algorithm  
    https://www.tutorialspoint.com/article/random-forest-vs-gradient-boosting-algorithm
[11] The AI Educator on Facebook: "Random Forest and Gradient Boosting are both ensemble learning methods that combine multiple decisio…"  
    https://www.facebook.com/groups/2059467967664033/posts/4228897427387732
[12] How is Gradient Boosting different from Random Forest? | AIML.com  
    https://aiml.com/how-is-gradient-boosting-different-from-random-forest
[13] Gradient Boosting Trees vs. Random Forests | Baeldung on Computer Science  
    https://www.baeldung.com/cs/gradient-boosting-trees-vs-random-forests
[14] Decision Tree Ensembles Compared | Ernesto Garbarino  
    https://garba.org/posts/2022/ensemble
[15] XGBoost vs. Random Forest vs. Gradient Boosting: Differences | Spiceworks - Spiceworks  
    https://www.spiceworks.com/tech/artificial-intelligence/articles/xgboost-vs-random-forest-vs-gradient-boosting
[16] Gradient Boosting Tree vs Random Forest  
    https://stats.stackexchange.com/questions/173390/gradient-boosting-tree-vs-random-forest
[17] machine learning - Gradient Boosting Tree vs Random Forest - Cross Validated  
    https://stats.stackexchange.com/questions/173390/gradient-boosting-tree-vs-random-forest?lastactivity=
[18] Both being tree based algorithm, how is random forest different from gradient boosting algorithm (GBM)? - Quora  
    https://www.quora.com/Both-being-tree-based-algorithm-how-is-random-forest-different-from-gradient-boosting-algorithm-GBM
[19] Medium  
    https://medium.com/@hassaanidrees7/gradient-boosting-vs-random-forest-which-ensemble-method-should-you-use-9f2ee294d9c6
[20] Gradient Boosting vs Random Forest  
    https://www.youtube.com/watch?v=bA37PEJKed0
[21] What Is Random Forest and Why Does It Matter? | NVIDIA Glossary  
    https://www.nvidia.com/en-us/glossary/data-science/random-forest

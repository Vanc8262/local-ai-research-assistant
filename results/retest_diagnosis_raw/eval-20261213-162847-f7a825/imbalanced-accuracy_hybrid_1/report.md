# Why can accuracy be misleading when one class is far rarer than the other, and what metrics and remedies are used instead?

### Why Accuracy is Misleading When One Class is Rarer

Accuracy can be dangerously misleading when a dataset suffers from severe class imbalance [1, 5, 11]. Because raw accuracy measures the overall proportion of successful predictions, it is heavily dominated by the majority class [3, 9]. A model can achieve an deceptively high accuracy score (such as 99%) simply by systematically predicting or defaulting to the common class while completely failing to identify a single instance of the rare minority class [1, 5, 8, 9].

For example, in a fraud detection or disease diagnosis scenario where 99% of the data belongs to the negative class, a naive model that catches zero positive cases will still report a 99% accuracy rate, rendering it completely useless for its actual purpose [5, 8, 13]. This phenomenon is known as the "accuracy paradox" [5, 14, 15]. Furthermore, accuracy treats false positives and false negatives as equivalent mistakes, ignoring the asymmetric real-world costs associated with each [8].

### Alternative Metrics Used Instead

To evaluate models honestly under class imbalance, practitioners rely on metrics that focus specifically on the minority class or account for class distribution [3, 15]:

*   **Precision:** Measures what fraction of observations predicted as the positive/minority class were actually positive ($TP / (TP + FP)$) [2]. This is critical when false alarms or false positives are expensive [11].
*   **Recall (Sensitivity):** Measures what fraction of all actual positive observations the model successfully identified ($TP / (TP + FN)$) [2, 8]. This is critical when missing a rare case (false negatives) is dangerous or costly [1, 8].
*   **F1-Score:** The harmonic mean of precision and recall, providing a single balanced metric that resists inflation [2, 3, 6, 11].
*   **Precision-Recall AUC (PR-AUC):** Considered a gold standard or preferred over ROC-AUC for rare-event detection [3, 11, 14]. Because precision reacts immediately to false positives, PR-AUC is much more sensitive to changes in performance when the positive class has low prevalence [3].
*   **Balanced Accuracy:** Averages recall across each class, giving them equal weight so that a model predicting only the majority class drops to a chance-level score (e.g., 50% for binary problems) [5, 8, 15].
*   **Matthews Correlation Coefficient (MCC):** An imbalance-robust metric that provides a more trustworthy evaluation than raw accuracy [5, 6, 15].

### Remedies and Fixes

To fix the performance and evaluation of models on imbalanced data, several levels of remedies can be applied:

1.  **Data-Level Resampling:** Modify the training distribution to rebalance the classes [11]. Techniques include random undersampling of the majority class, random oversampling of the minority class, and synthetic data generation methods like SMOTE, Borderline-SMOTE, or SVMSMOTE [2, 4, 6]. These methods must be paired with careful validation (such as stratified cross-validation) to avoid overfitting [6].
2.  **Algorithm-Level Fixes:** Use class weights or cost-sensitive loss functions to penalize mistakes on the minority class more heavily during training [1, 4, 11].
3.  **Decision Threshold Tuning:** Because the default 0.5 decision threshold is rarely optimal under severe imbalance, practitioners adjust the threshold based on review capacity or to minimize expected error costs [1, 3, 4].
4.  **Reframing the Problem:** When the class imbalance is extreme, the task can be completely reframed—for instance, treating it as an anomaly detection problem [1, 14].

## Sources

[1] HubSpot: Handling Class Imbalance: Metrics, Resampling, Class Weights and Decision Thresholds  
    https://prachub.com/interview-questions/handling-class-imbalance-metrics-resampling-class-weights-and-decision-thresholds
[2] GitHub - Maganpreet-Singh/imbalanced-data-handling-machine-learning: A comprehensive machine learning repository demonstrating practical techniques for handling imbalanced datasets, including undersampling, oversampling, SMOTE, ADASYN, class weighting, threshold tuning, ensemble methods, and evaluation using imbalance-aware metrics such as Precision, Recall, F1-Score, ROC-AUC, and PR-AUC. · GitHub  
    https://github.com/Maganpreet-Singh/imbalanced-data-handling-machine-learning
[3] Class Imbalance: Why Accuracy Misleads in Classification  
    https://metricgate.com/blogs/class-imbalance-accuracy-trap
[4] Class Imbalance Handling Techniques | MetricGate  
    https://metricgate.com/blogs/class-imbalance-handling-techniques
[5] What Is Class Imbalance? Full ML Guide + Fixes  
    https://www.articsledge.com/post/class-imbalance
[6] Mastering Class Imbalance in AI Metrics: 7 Proven Strategies (2026) 🎯 - ChatBench  
    https://www.chatbench.org/how-do-you-handle-class-imbalance-when-evaluating-the-performance-of-ai-models-using-metrics-such-as-precision-recall-and-accuracy
[7] Medium  
    https://ai.plainenglish.io/why-accuracy-is-a-misleading-metric-for-machine-learning-models-69a789f9dae5
[8] When can accuracy be misleading? | Machinoai  
    https://www.machinoai.in/concepts/machine-learning/when-can-accuracy-be-misleading
[9] Class imbalance should not throw you off balance: Choosing the right classifiers and performance metrics for brain decoding with imbalanced data - ScienceDirect  
    https://www.sciencedirect.com/science/article/pii/S1053811923004044
[10] Handling Imbalanced Datasets in Machine Learning: SMOTE, Oversampling & Undersampling Explained | Towards AI  
    https://towardsai.com/p/artificial-intelligence/handling-imbalanced-datasets-in-machine-learning-smote-oversampling-undersampling-explained
[11] Handling Imbalanced Data in Practice | MetricGate  
    https://metricgate.com/blogs/handling-imbalanced-data
[12] How to deal with imbalanced data in machine learning? - California Learning Resource Network  
    https://www.clrn.org/how-to-deal-with-imbalanced-data-in-machine-learning
[13] Handling Imbalanced Datasets in Machine Learning: SMOTE, Oversampling & Undersampling Explained | by Abinaya Subramaniam | Towards AI  
    https://pub.towardsai.net/handling-imbalanced-datasets-in-machine-learning-smote-oversampling-undersampling-explained-6a86116c1f41
[14] How to Handle Imbalanced Datasets in Machine Learning – Interview-Ready Guide  
    https://www.youtube.com/watch?v=hLQGGOMSUdw
[15] Accuracy | AI Wiki  
    https://aiwiki.ai/wiki/accuracy

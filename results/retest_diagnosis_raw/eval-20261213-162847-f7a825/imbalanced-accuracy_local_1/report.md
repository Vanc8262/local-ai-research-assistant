# Why can accuracy be misleading when one class is far rarer than the other, and what metrics and remedies are used instead?

In imbalanced datasets, where one class significantly outnumbers others, accuracy can be misleading because a model may predict only the majority class, thus achieving high accuracy while failing to identify the minority class, which may be the class of interest [1, 2]. For instance, a classifier might achieve 95% accuracy by always predicting the majority class, even if it completely fails to identify the minority class [1, 2].

To address this, alternative evaluation metrics and resampling methods are utilized [1].

Various metrics are employed to evaluate model performance fairly:
*   Commonly tracked metrics include the F1-score, Balanced Accuracy, and Geometric Mean (G-Me) [1].
*   Other metrics considered are F2-score, precision, recall, Brier-score, PR-AUC, and AUC [1, 3].
*   Precision/Recall-oriented measures, such as PR-AUC, are used to quantify model performance, as AUC may not be the best measure for datasets with very unbalanced classes [7, 9].
*   The F1-score and recall are often interpreted together with AUC to understand model performance [3].

**Data Balancing Methods:**
*   **Resampling Techniques:**
    *   **Oversampling:** Foundational techniques include the Synthetic Minority Over-sampling Technique (SMOTE) and its variants, such as Borderline SMOTE, K-Means SMOTE, and Safe-Level SMOTE [1, 2, 3].
    *   **Undersampling:** Techniques utilized include NearMiss and Tomek Links [2].
    *   **Hybrid and Ensemble Methods:** Combinations such as SMOTE-ENN, SMOTE-Tomek, and SMOTE+OCSVM, as well as ensemble strategies like SMOTEBoost, RUSBoost, and Balanced Random Forest, are used [2, 8].
    *   Advanced Methods: These extend beyond traditional techniques to include adaptive methods (MWMOTE, AMDO), deep generative models (generative adversarial networks and variational autoencoders) [2].
*   **Model and Process Strategies:**
    *   Class weights tuning is a strategy used to handle imbalance [3, 4].
    *   Decision Threshold Calibration is noted as a consistently effective technique for handling class imbalance [3].
    *   Cost-sensitive classification and generative augmentation programs have been used to improve the identification of infrequent failures [9, 4].

## Sources

[1] Sakinat-Folorunso/Class-Imbalance-Problem  
    https://github.com/Sakinat-Folorunso/Class-Imbalance-Problem
[2] Data Balancing Strategies: A Systematic Survey of Resampling and Augmentation Methods  
    http://arxiv.org/abs/2505.13518v3
[3] Balancing the Scales: A Comprehensive Study on Tackling Class Imbalance in Binary Classification  
    https://huggingface.co/papers/2409.19751
[4] Best Eval Metric for Credit Scoring: ROC AUC/PR AUC/F1?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/565291/best-eval-metric-for-credit-scoring-roc-auc-pr-auc-f1
[5] class imbalance - applied SMOTE - next steps  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/10113/class-imbalance-applied-smote-next-steps
[6] What does high auc score but poor f1 indicate for imbalanced dataset?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/565488/what-does-high-auc-score-but-poor-f1-indicate-for-imbalanced-dataset
[7] When is an AUC score misleadingly high?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/360017/when-is-an-auc-score-misleadingly-high
[8] SMOTE oversampling for class imbalanced dataset introduces bias in final distribution  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/77142/smote-oversampling-for-class-imbalanced-dataset-introduces-bias-in-final-distr
[9] Breaking the Homogeneity Assumption: Specialized Multi-Generator Adversarial Learning for Rare Failure Detection in Predictive Maintenance  
    http://arxiv.org/abs/2607.19153v1

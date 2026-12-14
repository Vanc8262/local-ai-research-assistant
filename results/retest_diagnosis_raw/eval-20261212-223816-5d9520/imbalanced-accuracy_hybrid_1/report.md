# Why can accuracy be misleading when one class is far rarer than the other, and what metrics and remedies are used instead?

### Why Accuracy is Misleading Under Class Imbalance

Accuracy can be heavily misleading when one class is far rarer than the other—a phenomenon known as the **accuracy paradox** (or false positive paradox) [3], [5]. Because standard classifiers are designed to minimize overall errors, a model faced with extreme skew (e.g., where 98% or 99% of the instances belong to the majority class) can achieve an deceptively impressive accuracy—such as 98% or 99%—simply by predicting the majority class exclusively [2], [5], [11], [13].

In this scenario, the model registers a True Positive Rate (Recall) of 0% for the minority class, meaning it completely fails to detect what it was built to find (such as fraud, rare diseases, or critical anomalies) [2], [5], [13]. Accuracy fails because it lacks sensitivity to class-specific performance, rewarding a trivial or lazy model for merely getting the common, uninteresting cases right [3], [11], [13].

### Alternative Metrics Used Instead

To evaluate models properly under severe class imbalance, data scientists rely on a portfolio of alternative metrics rather than a single global accuracy score [2], [8]:

* **Confusion Matrix:** Essential for looking beyond a single number to inspect all four outcomes (True Positives, False Positives, True Negatives, and False Negatives), revealing the exact trade-offs and mistakes a model makes [1], [2], [7].
* **Precision and Recall (Sensitivity):** Recall measures how many of the actual minority cases were caught ($\frac{TP}{TP + FN}$), while precision measures how many of the flagged positives were actually real ($\frac{TP}{TP + FP}$) [11]. Depending on the problem, one is prioritized: recall is favored when missing a positive is expensive (e.g., cancer, fraud), whereas precision is weighted higher when false alarms are costly [1].
* **F1-Score:** The harmonic mean of precision and recall [6]. Because the harmonic mean punishes extreme imbalances—dropping near zero if either precision or recall fails—it provides a much more robust single-number summary than accuracy [6].
* **Precision-Recall AUC (PR-AUC / AUPRC):** More informative than ROC-AUC when the positive class is exceedingly rare, as ROC-AUC can remain overly optimistic under extreme skew [1], [4], [9], [12].
* **Matthews Correlation Coefficient (MCC):** A balanced metric ranging from -1 to +1 that accounts for all four cells of the confusion matrix and only yields a high score when the model performs genuinely well across both majority and minority classes, regardless of distribution differences [9], [13].
* **Balanced Accuracy and Other Averages:** Balanced accuracy averages recall across individual classes to prevent the majority class from dominating the evaluation [2], [11].

### Remedies for Class Imbalance

To fix underlying imbalance issues and improve minority-class detection, several technical remedies are applied during training and evaluation [3]:

* **Resampling Strategies (Oversampling and Undersampling):**
  * *Oversampling (e.g., SMOTE - Synthetic Minority Over-sampling Technique):* Generates synthetic minority-class observations by interpolating between neighboring minority samples in feature space, helping the model attend to rare cases without needing new data collection [1], [10]. However, it risks overfitting or inflating false positives if applied to noisy/overlapping classes [1], [11].
  * *Undersampling:* Randomly reduces majority-class data to balance the classes; it is fast and simple, but throws away potentially useful majority data [1].
* **Class Weighting:** Integrates penalty weights directly into the loss function so that misclassifying the rare class incurs a higher penalty [1]. This keeps all original data, avoids synthetic artifacts, and integrates cleanly with most algorithms [1].
* **Decision-Threshold Tuning:** Because the default 0.5 classification threshold is rarely optimal under imbalance, shifting or tuning the threshold on a validation set is a cheap and effective way to boost minority recall (often significantly) without retraining the model [1], [8], [11].

## Sources

[1] Class Imbalance: Why Accuracy Misleads in Classification  
    https://metricgate.com/blogs/class-imbalance-accuracy-trap
[2] Which Metrics Should Be Used to Evaluate a Classification Model in 2026?  
    https://ones.com/blog/which-metrics-should-be-used-to-evaluate-a-classification-model-in-2026
[3] Accuracy paradox — Grokipedia  
    https://grokipedia.com/page/Accuracy_paradox
[4] Why Accuracy Is a Misleading Metric for Machine Learning Models | by Ali Arslan | Jan, 2026 | Artificial Intelligence in Plain English  
    https://medium.com/@aliarslanalvi/why-accuracy-is-a-misleading-metric-for-machine-learning-models-69a789f9dae5
[5] Guide to Handle Class Imbalance in Machine Learning | Sahil M  
    https://isahil.me/blogs/class_imbalance_in_machine_learning
[6] SMOTE vs Class Weights: Imbalanced Classification  
    https://sesen.ai/blog/class-imbalance-downsampling-smote-comprehensive-guide
[7] Handling Imbalanced Datasets in Data Science: SMOTE & Class Weights  
    https://futuretechcareerhub.github.io/data-science-learning-roadmap/blogs/data-science-imbalanced-datasets-smote-class-weights.html
[8] Mastering Class Imbalance in AI Metrics: 7 Proven Strategies (2026) 🎯 - ChatBench  
    https://www.chatbench.org/how-do-you-handle-class-imbalance-when-evaluating-the-performance-of-ai-models-using-metrics-such-as-precision-recall-and-accuracy
[9] Classification Evaluation Metrics - Complete Guide | AI Wiki  
    https://artificial-intelligence-wiki.com/machine-learning/model-evaluation-and-validation/classification-evaluation-metrics
[10] GitHub - Maganpreet-Singh/imbalanced-data-handling-machine-learning: A comprehensive machine learning repository demonstrating practical techniques for handling imbalanced datasets, including undersampling, oversampling, SMOTE, ADASYN, class weighting, threshold tuning, ensemble methods, and evaluation using imbalance-aware metrics such as Precision, Recall, F1-Score, ROC-AUC, and PR-AUC. · GitHub  
    https://github.com/Maganpreet-Singh/imbalanced-data-handling-machine-learning
[11] SMOTE vs Class Weights for Imbalance | MetricGate  
    https://metricgate.com/blogs/smote-vs-class-weights
[12] SMOTE for Imbalanced Classification with Python: A Practical, Modern Guide (2026) – TheLinuxCode  
    https://thelinuxcode.com/smote-for-imbalanced-classification-with-python-a-practical-modern-guide-2026
[13] Imbalanced Data Classification: SMOTE, Class Weights, AUPRC & Threshold Tuning  
    https://www.youtube.com/watch?v=yPI5kKtI5_Q

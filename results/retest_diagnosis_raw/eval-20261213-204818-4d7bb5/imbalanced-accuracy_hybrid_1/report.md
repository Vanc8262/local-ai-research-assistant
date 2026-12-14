# Why can accuracy be misleading when one class is far rarer than the other, and what metrics and remedies are used instead?

### Why Accuracy Can Be Misleading When One Class is Far Rarer

Accuracy is calculated as the total number of correct predictions divided by the total number of predictions [1][2][3]. When one class is extremely rare (such as 0.1% fraudulent transactions or rare diseases), accuracy becomes deeply misleading because it is heavily dominated by the majority class [1, 2, 3].

Under such extreme class imbalance:
* **Swamped Numerators:** The massive volume of True Negatives (TN) dwarfs all other values in the confusion matrix, rendering crucial metrics like True Positives (TP) and False Negatives (FN) virtually weightless in the final accuracy calculation [9].
* **Concealed Risk:** High aggregate accuracy completely hides the model's actual performance where the risk resides, creating a false sense of security for high-impact decisions like fraud detection or medical diagnosis [2, 7].

### Alternative Metrics Used Instead

To accurately evaluate performance on imbalanced datasets, practitioners utilize alternative metrics that focus heavily on the minority class and error types:

* **Confusion Matrix:** Rather than hiding results in a single average, a confusion matrix displays the explicit counts of True Positives, True Negatives, False Positives, and False Negatives, allowing a direct look at per-class behavior [2, 5, 13].
* **Precision:** Measures how many of the items predicted as positive were actually positive ($TP / (TP + FP)$) [2][9]. This is vital when false alarms (false positives) are costly or erode trust [2, 9].
* **Recall (Sensitivity / True Positive Rate):** Measures how many of the actual positive cases the model successfully detected ($TP / (TP + FN)$) [2][9]. This is critical when missing a positive case (false negative) is catastrophic, such as in cancer screening or fraud detection [2, 9].
* **Balanced Accuracy:** Averages sensitivity (recall) and specificity, ensuring that each class is given equal weight regardless of its size (e.g., a completely failing classifier scores 50% rather than 99%) [2].
* **Matthews Correlation Coefficient (MCC):** Considers all four cells of the confusion matrix (TP, TN, FP, FN) and yields a high score only if the model performs well across all categories, making it robust to extreme skew [5, 11, 13, 15].
* **Precision-Recall AUC (PR-AUC):** While standard ROC-AUC can remain overly optimistic under severe imbalance because of a massive true negative rate, PR-AUC focuses directly on minority class performance and precision-recall trade-offs [1, 3, 5].
* **Business-Driven Metrics:** Ultimately, statistical metrics are often supplemented or replaced by domain-specific measures such as fraud prevented, revenue uplift, cost saved, or risk minimized [3].

### Remedies for Class Imbalance

Beyond changing evaluation metrics, several strategies are employed to improve model training and handling of skewed data:

* **Resampling Techniques:** Rebalancing the training data through oversampling (e.g., duplicating minority class examples or using methods like SMOTE) or undersampling forces the model to pay more attention to underrepresented cases, though they must be carefully validated to avoid overfitting or distorting data properties [5, 8, 18].
* **Cost-Sensitive Learning:** Adjusting the algorithm to heavily penalize misclassifications of the minority class, allowing the model to adapt to unequal error costs without requiring complete data retraining [8, 10, 11].
* **Stratified Sampling:** Utilizing stratified splits during cross-validation ensures that the rare class ratio is properly preserved across training and testing subsets [5, 12].
* **Threshold Tuning:** Modifying the decision threshold rather than relying on default cutoffs to better align model behavior with business priorities and specific error-cost tradeoffs [11].

## Sources

[1] ML Model Evaluation Metrics: Why Accuracy Lies and What to Use Instead  
    https://pristren.com/blog/ml-model-evaluation-metrics-guide
[2] When can accuracy be misleading? | Machinoai  
    https://www.machinoai.in/concepts/machine-learning/when-can-accuracy-be-misleading
[3] Medium  
    https://ai.plainenglish.io/why-accuracy-is-a-misleading-metric-for-machine-learning-models-69a789f9dae5
[4] Medium  
    https://aliarslanalvi.medium.com/why-accuracy-is-a-misleading-metric-for-machine-learning-models-69a789f9dae5
[5] Mastering Class Imbalance in AI Metrics: 7 Proven Strategies (2026) 🎯 - ChatBench  
    https://www.chatbench.org/how-do-you-handle-class-imbalance-when-evaluating-the-performance-of-ai-models-using-metrics-such-as-precision-recall-and-accuracy
[6] Evaluation metrics under class imbalance in machine learning: a methodological analysis  
    https://iopscience.iop.org/article/10.1088/2632-2153/aeb9a4/pdf
[7] What would it take for PR curves to beat accuracy on class imbalance?  
    https://nhimg.org/community/ai-beyond-identity/class-imbalance-in-model-evaluation-are-your-metrics-keeping-up
[8] Cost-Sensitive Evaluation for Binary Classifiers  
    https://arxiv.org/html/2510.22016v1
[9] Class Imbalance: Why Accuracy Misleads in Classification  
    https://metricgate.com/blogs/class-imbalance-accuracy-trap
[10] Predictive Accuracy: A misleading performance measure for highly imbalanced data  
    https://www.linkedin.com/pulse/predictive-accuracy-misleading-performance-measure-highly-akosa
[11] Mastering Class Imbalance in AI Metrics: 7 Proven Strategies (2026) 🎯 - ChatBench  
    https://www.chatbench.org/how-do-you-handle-class-imbalance-when-evaluating-the-performance-of-ai-models-using-metrics-such-as-precision-recall-and-accuracy
[12] Medium  
    https://medium.com/@dewasheesh.rana/class-imbalance-in-machine-learning-the-complete-2025-guide-with-code-math-visuals-best-731edc76fd1c
[13] Handling Class Imbalance in Machine Learning | by Okan Yenigün | Python in Plain English  
    https://python.plainenglish.io/handling-class-imbalance-in-machine-learning-cb1473e825ce
[14] Balancing the Scales: Techniques for Imbalanced Data in Machine Learning Classification  
    https://www.linkedin.com/pulse/balancing-scales-techniques-imbalanced-data-machine-learning-andrew-f-w7uee
[15] 1330506.pdf  
    https://www.authorea.com/doi/pdf/10.22541/au.175666516.63936610
[16] Confusion Matrix in Machine Learning: Best Practices, Trends  
    https://www.linkedin.com/pulse/confusion-matrix-machine-learning-understanding-metrics-galdf
[17] Optimizing ML Performance with Confusion Matrix Metrics  
    https://www.exgenex.com/article/confusion-matrix-metrics
[18] Why Accuracy Isn't Enough: Understanding Class Imbalance and Model Evaluation in Machine Learning | AWS Builder Center  
    https://builder.aws.com/content/3FXJrak6wwKu4xMdDoHPL0mvFcC/why-accuracy-isnt-enough-understanding-class-imbalance-and-model-evaluation-in-machine-learning

# Why can accuracy be misleading when one class is far rarer than the other, and what metrics and remedies are used instead?

Accuracy can be misleading when one class is far rarer because classifiers tend to favor the majority class, leading to sub-optimal model performance [8]. In imbalanced datasets, a classifier may achieve 95% accuracy by always predicting the majority class, even while completely failing to identify the minority class, which may be the class of interest [3]. Accuracy primarily reflects the performance of the majority class, often neglecting the minority class’s predictive success [5]. This can present an overly optimistic view of performance in applications involving rare events, such as fraud detection or disease outbreak prediction [5].

To address this, alternative metrics and resampling are considered key to fair evaluation [3]. Metrics that are used instead include:
*   The Matthews correlation coefficient (MCC) is described as more informative and reliable than accuracy, F1 score, bookmaker informedness, markedness, and balanced accuracy [4].
*   MCC and F2 score align more closely with deployment-relevant costs [1].
*   PR-AUC provides threshold-independent ranking [1].
*   H-measure integrates cost sensitivity [1].
*   A comprehensive evaluation framework may include F1 score, ROC AUC, PR AUC, MCC, and Cohen’s Kappa [5].
*   Additional metrics tracked include F2 score, precision, recall, Brier-score, PR-AUC, and AUC [7].

Remedies used to handle class imbalance include:
*   Applying resampling techniques such as SMOTE (Synthetic Minority Over-sampling), ADASYN, RandomOverSampler/RandomUnderSampler, Tomek Links, and Edited Nearest Neighbours (ENN) [3].
*   Strategies for handling class imbalance include Synthetic Minority Over-sampling Technique (SMOTE), Class Weights tuning, and Decision Threshold Calibration [7].
*   Advanced SMOTE extensions include Distance ExtSMOTE, Dirichlet ExtSMOTE, FCRP SMOTE, and BGMM SMOTE [8].
*   QC-SMOTE is a quality-controlled oversampling framework [6].
*   The findings recommend a shift to a multi-metric evaluation framework, suggesting MCC and F2 as primary indicators, supplemented by PR-AUC and H-measure [1].

## Sources

[1] Why ROC-AUC Is Misleading for Highly Imbalanced Data: In-Depth Evaluation of MCC, F2-Score, H-Measure, and AUC-Based Metrics Across Diverse Classifiers  
    https://doi.org/10.3390/technologies14010054
[2] A Closer Look at AUROC and AUPRC under Class Imbalance  
    https://huggingface.co/papers/2401.06091
[3] Sakinat-Folorunso/Class-Imbalance-Problem  
    https://github.com/Sakinat-Folorunso/Class-Imbalance-Problem
[4] The Benefits of the Matthews Correlation Coefficient (MCC) Over the Diagnostic Odds Ratio (DOR) in Binary Classification Assessment  
    https://doi.org/10.1109/access.2021.3068614
[5] Comprehensive Analysis of Random Forest and XGBoost Performance with SMOTE, ADASYN, and GNUS Under Varying Imbalance Levels  
    https://doi.org/10.3390/technologies13030088
[6] QC-SMOTE: Quality-Controlled SMOTE for Imbalanced Classification  
    http://arxiv.org/abs/2606.24625v1
[7] Balancing the Scales: A Comprehensive Study on Tackling Class Imbalance in Binary Classification  
    https://huggingface.co/papers/2409.19751
[8] Enhancing SMOTE for imbalanced data with abnormal minority instances  
    https://doi.org/10.1016/j.mlwa.2024.100597

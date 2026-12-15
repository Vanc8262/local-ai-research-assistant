# How do SHAP values explain a machine learning model's predictions?

SHAP (SHapley Additive exPlanations) values explain a machine learning model’s predictions by quantifying the precise contribution of each input feature to a specific model output [1], [5]. Rooted in cooperative game theory (specifically Lloyd Shapley’s concept of Shapley values), SHAP frames the prediction task as a cooperative game [5], [11]. In this framework:
* **The "Players"** are the input features of a specific data instance [11], [20].
* **The "Payout"** is the model's prediction for that instance, measured relative to a baseline or expected average model output (such as the mean target value across a background dataset) [11], [20].
* **The "Coalition"** represents subsets of features whose values are known or revealed to the model [20].

### How SHAP Calculates Feature Contributions
To determine how much a single feature pushed a prediction up or down, SHAP computes the feature's average marginal contribution across all possible feature orderings (coalitions) [7], [11]. Because a feature's impact often depends on which other features are already present, SHAP averages its marginal effects across every possible combination to ensure a fair and consistent distribution of credit [11], [19].

* **Positive SHAP values** indicate that a feature's actual value pushed the model's prediction *above* the baseline average (acting in favor of a higher prediction) [7], [15].
* **Negative SHAP values** indicate that a feature pushed the prediction *below* the baseline average [7], [15].

### Core Mathematical Properties
SHAP stands out from other interpretation methods due to strict axiomatic guarantees, notably its **additive property** [1], [7]:
* **Local Accuracy and Additivity:** The sum of all individual SHAP values for an instance, when added to the model's baseline expected value, equals the exact model prediction for that instance [10], [30]. Expressed mathematically, the model output $f(x) = \text{base value} + \sum (\text{SHAP values})$ [10].

### Local and Global Interpretability
SHAP values provide a versatile approach to model interpretation, bridging individual and overall model behavior [5], [16]:
* **Local Explanations:** By evaluating rows individually, SHAP explains why a model made a particular decision for a single data point [2], [16].
* **Global Explanations:** By aggregating SHAP values (such as taking the average of the absolute SHAP values across an entire dataset), analysts can construct global feature importance rankings and summary plots (like beeswarm plots) to understand overarching model trends and how feature values universally influence outcomes [2], [5].

## Sources

[1] How SHAP Values Explain Machine Learning Models - ScienceInsights  
    https://scienceinsights.org/how-shap-values-explain-machine-learning-models
[2] How SHAP Values Explain Machine Learning Models - ScienceInsights  
    https://scienceinsights.org/how-shap-values-explain-machine-learning-models
[3] 18 SHAP – Interpretable Machine Learning  
    https://christophm.github.io/interpretable-ml-book/shap.html#shap-interaction-values
[4] 18 SHAP – Interpretable Machine Learning  
    https://christophm.github.io/interpretable-ml-book/shap.html#fig-force-plots
[5] SHAP Values for Model Interpretability | MetricGate  
    https://metricgate.com/blogs/shap-values-model-interpretability
[6] GitHub - trishcho/shap: SHAP (SHapley Additive exPlanations) is a game theoretic approach to explain the output of any machine learning model. It connects optimal credit allocation with local explanations using the classic Shapley values from game theory and their related extensions (see papers for details and citations) · GitHub  
    https://github.com/trishcho/shap
[7] What Is SHAP (Shapley Additive Explanations) | Arize AI  
    https://arize.com/glossary/shap-shapley-additive-explanations
[8] How to interpret and explain your machine learning models using SHAP values  
    https://www.linkedin.com/pulse/how-interpret-explain-your-machine-learning-models-using-shap-
[9] SHAP Values in Python: Explain Your Machine Learning Model Predictions | by Sam Austin | Dec, 2025 | Medium  
    https://medium.com/@digitalconsumer777/shap-values-in-python-explain-your-machine-learning-model-predictions-031d0dc5c544
[10] Explaining Machine Learning Models: A Non-Technical Guide to Interpreting SHAP Analyses  
    https://www.aidancooper.co.uk/a-non-technical-guide-to-interpreting-shap-analyses
[11] SHAP Value Analysis Explained: Shapley Theory, Formula & Python Guide  
    https://suchibrata.in/blog/machine-learning/shap-value-analysis
[12] Issue #88 - Introduction to SHAP values  
    https://mlpills.substack.com/issue-88-introduction-to-shap-values
[13] Kernel Shap | XAI  
    https://xai-blog.netlify.app/docs/groups/kernel-shap
[14] Introduction to SHapley Additive exPlanations (SHAP) — XAI Tutorials  
    https://xai-tutorials.readthedocs.io/en/stable/_model_agnostic_xai/shap.html
[15] SHAP in Machine Learning: A Complete Guide for 2026  
    https://www.upgrad.com/blog/shap-in-machine-learning
[16] Understanding SHAP Values: Making Machine Learning Explainable | IPC Global  
    https://www.ipc-global.com/resources-insights/understanding-shap-values%3A-making-machine-learning-explainable
[17] Unlocking SHAP Values in Machine Learning  
    https://www.numberanalytics.com/blog/ultimate-guide-to-shap-values-in-machine-learning
[18] SHAP (SHapley Additive exPlanations) – Melan  
    https://themelan.com/encyclopedia/shap-shapley-additive-explanations
[19] Unraveling Model Predictions: A Deep Dive into SHAP (SHapley Additive exPlanations)  
    https://www.linkedin.com/pulse/unraveling-model-predictions-deep-dive-shap-shapley-additive-explanations
[20] SHAP Values Explained: Theory, Python and Plots | DataAspirant  
    https://dataaspirant.com/blog/shap-values-explained
[21] Lecture 19: Explainability: SHAP  
    https://www.engineering.upenn.edu/~obastani/cis7000/spring2024/docs/lecture19.pdf
[22] Medium  
    https://medium.com/@jamesaaa100/shap-explain-any-machine-learning-model-in-python-c9d86b24ad4f
[23] SHAP - Learn AI  
    https://ai.miraheze.org/wiki/SHAP
[24] Leveraging SHAP Values for Model Insights and Enhanced Performance - GeeksforGeeks  
    https://www.geeksforgeeks.org/leveraging-shap-values-for-model-insights-and-enhanced-performance
[25] SHAP Values: An Intersection Between Game Theory and Artificial Intelligence  
    https://www.holisticai.com/blog/shap-values-game-theory-and-ai
[26] A Theoretical Guide to SHAP Values  
    https://www.linkedin.com/pulse/theoretical-guide-shap-values-vikram-dev-dedec
[27] SHAP (SHapley Additive exPlanations) | AI Wiki  
    https://aiwiki.ai/wiki/shap
[28] SHAP (SHapley Additive exPlanations)-A Complete guide to SHAP Values | PDF  
    https://www.slideshare.net/slideshow/shap-shapley-additive-explanations-a-complete-guide-to-shap-values/271061296
[29] Explain Your Machine Learning Model Predictions with GPU-Accelerated SHAP | NVIDIA Technical Blog  
    https://developer.nvidia.com/blog/explain-your-machine-learning-model-predictions-with-gpu-accelerated-shap
[30] Medium  
    https://kishanakbari.medium.com/understanding-shap-values-unlocking-interpretability-in-machine-learning-ee1f4a9b3a8c

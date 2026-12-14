# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

Gradient Boosting builds an ensemble of decision trees sequentially, adding predictors one after another where each new predictor corrects the errors of its predecessor [1]. Unlike AdaBoost, which tweaks instance weights at every iteration, Gradient Boosting fits the new predictor to the residual errors made by the previous predictor [1]. This method constructs an additive model in a forward stage-wise fashion, allowing for the optimization of arbitrary differentiable loss functions [2]. In each stage, a regression tree is fit on the negative gradient of the given loss function [2]. The final prediction is a weighted sum of these sequential predictors [3].

Random Forest is formed by bagging any kind of estimator, but when applied to decision trees with additional technicalities, it is called Random Forest [2]. In contrast, boosting improves unstable learners like decision trees by fitting subsequent weak estimators on residuals sequentially [2]. While boosting trains trees sequentially to correct mistakes, modern implementations like XGBoost and LightGBM allow individual decision trees to be trained in parallel because nodes in the same depth do not depend on each other [4]. Furthermore, some variations combine both methods, such as "Boosted Bagged Trees," where a single random sample of samples and features might be used periodically during the boosting rounds before fitting a tree [3].

Sources indicate that Gradient Boosting allows for building predictive functions of great complexity by layering on complexity slowly, unlike fitting a complex model in one go which can lead to high variance [6]. If subsample parameters are set (e.g., to 0.75), only that percentage of rows is used per tree building, and all following trees focus on correcting mistakes rather than being built parallelly on the remaining data [7].

## Sources

[1] Ankitkumargautam/GradientBoosting  
    https://github.com/Ankitkumargautam/GradientBoosting
[2] Are "Gradient Boosting Machines (GBM)" and GBDT exactly the same thing?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/81963/are-gradient-boosting-machines-gbm-and-gbdt-exactly-the-same-thing
[3] Boosting AND Bagging Trees (XGBoost, LightGBM)  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/372634/boosting-and-bagging-trees-xgboost-lightgbm
[4] When is Gradient Descent invoked on the objective function while running XGboost?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/14007/when-is-gradient-descent-invoked-on-the-objective-function-while-running-xgboo
[5] Highest Voted 'gradient-boosting-decision-trees' Questions  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/tagged/gradient-boosting-decision-trees
[6] Understanding gradient boosting  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/335859/understanding-gradient-boosting
[7] how does `subsample` parameter work in boosting algorithms like xgboost and lightgbm?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/576776/how-does-subsample-parameter-work-in-boosting-algorithms-like-xgboost-and-ligh
[8] Explainable Gradient Boosting for Transparent Phishing URL Detection: A Cross-Dataset, Statistically Validated SHAP Analysis of XGBoost, LightGBM, and CatBoost  
    https://doi.org/10.32604/jcs.2026.089357
[9] Flight Delay Prediction Based on Gradient Boosting Ensemble Techniques  
    https://doi.org/10.1109/icosst57195.2022.10016828
[10] Interpretable machine learning with an ensemble of gradient boosting machines  
    https://doi.org/10.1016/j.knosys.2021.106993
[11] SusanSagwa/Energy-Consumption-Prediction-In-Smart-Buildings-Using-Ensemble-Learning  
    https://github.com/SusanSagwa/Energy-Consumption-Prediction-In-Smart-Buildings-Using-Ensemble-Learning
[12] Beyond Rejection: The Second Chance of Credit Powered by XGBoost  
    https://doi.org/10.58830/ozgur.pub1403.c5643

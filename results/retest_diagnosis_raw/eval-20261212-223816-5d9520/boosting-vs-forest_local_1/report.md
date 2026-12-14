# How does gradient boosting build an ensemble of decision trees, and how does that differ from a random forest?

Gradient boosting builds an ensemble by adding new models to the ensemble sequentially [1]. The main idea of boosting is to add new models to the ensemble sequentially [1]. Gradient boosting is an ensemble learning algorithm that builds models sequentially, where each new model corrects the errors of the previous model [2]. The family of boosting methods uses a different, constructive strategy of ensemble formation [1]. Each new tree is added to the ensemble to compensate for the shortcomings of all previous trees combined [3]. Gradient boosting builds models sequentially, minimizing errors by using gradient descent on the loss function [3]. In this process, the new model is fitted to the residual errors, which is the difference between the predicted and actual values of the previous model [3].

The family of boosting methods is based on a different, constructive strategy of ensemble formation compared to common ensemble techniques like random forests [1].

## Sources

[1] Gradient boosting machines, a tutorial  
    https://doi.org/10.3389/fnbot.2013.00021
[2] surajsingh241205/Gradient-Boosting-Regression  
    https://github.com/surajsingh241205/Gradient-Boosting-Regression
[3] Mizaguu/Gradient-boosting  
    https://github.com/Mizaguu/Gradient-boosting
[4] A comparative analysis of gradient boosting algorithms  
    https://doi.org/10.1007/s10462-020-09896-5
[5] Interpretable machine learning with an ensemble of gradient boosting machines  
    https://doi.org/10.1016/j.knosys.2021.106993
[6] SusanSagwa/Energy-Consumption-Prediction-In-Smart-Buildings-Using-Ensemble-Learning  
    https://github.com/SusanSagwa/Energy-Consumption-Prediction-In-Smart-Buildings-Using-Ensemble-Learning
[7] Flight Delay Prediction Based on Gradient Boosting Ensemble Techniques  
    https://doi.org/10.1109/icosst57195.2022.10016828
[8] A Gradient-Based Boosting Algorithm for Regression Problems  
    https://proceedings.neurips.cc/paper_files/paper/2000/hash/8d9fc2308c8f28d2a7d2f6f48801c705-Abstract.html

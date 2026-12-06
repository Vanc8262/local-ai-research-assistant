# Referee calibration spot check 3 (bench v1, middle rule, new holdout pairs)

15 of the 60 new pairs, drawn with seed 20261206, now with Claude's label, note and the evidence in **bold** (added at Van's request, so no longer blind). Put `supported`, `not_supported` or `unclear` in the `label` column of `calibration_v1_extra_spot.csv` (one of those three words only) and your name in `labeller`, or fill the label lines below.

**Rule (agreed 2026-11-29):** judge only against the passages of this one source, not against what you know is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A sentence whose main point isn't in this source (including remarks about what other sources say) is `not_supported`. `unclear` only when you can't tell.


## x039: source [1] SHAP Skills — A Guide to Explaining Machine Learning Models and ...

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

>  theoretical foundations. Frequently Asked Questions What do SHAP values mean? SHAP values represent how much each feature contributes to a model’s prediction, measured as the deviation relative to the model’s baseline expected value. A positive SHAP value indicates that the feature pushes the prediction higher, while a negative value indicates that it pushes the prediction lower. The absolute value reflects the strength of the impact. **The SHAP values across all features sum to the difference between the prediction and the baseline**, making the explanations additive, intuitive, and trustworthy. How do I choose the right SHAP explainer? Choose based on model type: Tree models (XGBoost, LightGB

> tween the prediction and the baseline, making the explanations additive, intuitive, and trustworthy. How do I choose the right SHAP explainer? Choose based on model type: Tree models (XGBoost, LightGBM, Random Forest) use TreeExplainer (fast and accurate); Deep learning models (TensorFlow, PyTorch) use DeepExplainer or GradientExplainer ; Linear models use LinearExplainer (extremely fast); Other black-box models use KernelExplainer (slower but general). If you’re unsure, use shap.Explainer to automatically select the best algorithm. How do I use SHAP in production? Deploying SHAP in production typically involves these steps: train and save the model, create and save the explainer, build an e

> onitor explanation quality. You can precompute SHAP values for batch predictions, and for API responses compute only the top N most important features to improve performance. It’s recommended to use joblib caching to store explainer objects and avoid repeated initialization overhead. Author @ K-Dense-AI Category Development Tools Install Hot 62 Download and extract to your skills directory Download View Copy command and send to AI Agent for auto-install: https://openskills.cc/api/download?slug=k-dense-ai-skills-shap&locale=en&source=copy

SHAP values represent how much each feature contributes to a model's prediction, measured as the deviation relative to the model's baseline expected value.

> se Cases Model Explanation and Feature Analysis : When you need to understand why a model makes a specific prediction, SHAP can compute each feature’s contribution, generate visualizations (such as waterfall plots, beeswarm plots, and force plots), and help explain individual predictions or the behavior of the entire model. Model Debugging and Validation : Used to identify samples with prediction errors, check for data leakage, validate whether feature relationships align with business logic, and analyze performance differences across different subgroups. Fairness and Bias Analysis : Detect whether a model is biased toward specific groups, analyze how protected attributes (e.g., gender, age)

> d analyze performance differences across different subgroups. Fairness and Bias Analysis : Detect whether a model is biased toward specific groups, analyze how protected attributes (e.g., gender, age) affect predictions, discover potential proxy features, and ensure the model meets fairness requirements. Core Features Multi-Model Support and Dedicated Explainers : The SHAP skill supports all major model types, including tree models (XGBoost, LightGBM, CatBoost, Random Forest), deep learning models (TensorFlow, PyTorch), linear models, and black-box models. It provides dedicated explainers (TreeExplainer, DeepExplainer, LinearExplainer, KernelExplainer) to optimize computation performance and

> ls (TensorFlow, PyTorch), linear models, and black-box models. It provides dedicated explainers (TreeExplainer, DeepExplainer, LinearExplainer, KernelExplainer) to optimize computation performance and accuracy for different models. Rich Visualization Outputs : Supports generating multiple SHAP charts, including waterfall plots (detailed decomposition for a single prediction), beeswarm plots (global feature importance distribution), bar charts (feature importance summaries), scatter plots (feature vs. prediction relationships), force plots (interactive visualizations), and heatmaps (comparisons across multiple samples). These help you understand the model from different angles. End-to-End Wor

**Claude's label:** `not_supported` (meta remark about other sources; not stated here)

**Van's label:** 


## x054: source [1] Lazy / eager API - Polars documentation

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** Exploratory data analysis: When quickly inspecting intermediate results is helpful, or when the query is uncertain and evolving .

> ntly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call `collect` to inform `Polars` that you want to execute it. In the section on Lazy API we will go into more details on its implementation. In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. In general the lazy API should be preferred **unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like**.

> intln! ( "{}" , df_agg ); In this example we use the eager API to: Read the iris dataset . Filter the dataset based on sepal length Calculate the mean of the sepal width per species Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. In this case: Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. Projection pushdown: Select only the columns that are nee

> ollect to inform Polars that you want to execute it. In the section on Lazy API we will go into more details on its implementation. Eager API In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. When to use which In general the lazy API should be preferred **unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like**. Cookie consent We use cookies to recognize your repeated visits and preferences, as well as to measure the effectivene

> csv")  . gt(5.0); let  df_small  =  df. filter(& mask) ?; let  df_agg  =  df_small  . In this example we use the eager API to:. 1. Read the iris dataset. 2. Filter the dataset based on sepal length. Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. * Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. * Projection pushdown: Select only the columns that 

> Lazy / eager API - Polars documentation Skip to content Lazy / eager API Polars supports two modes of operation: lazy and eager. In the eager API the query is executed immediately while in the lazy API the query is only evaluated once it is 'needed'. Deferring the execution to the last minute can have significant performance advantages that is why the Lazy API is preferred in most cases. Let us demonstrate this with an example: Python Rust read_csv df = pl . read_csv ( "docs/data/iris.csv" ) df_small = df . filter ( pl . col ( "sepal_length" ) > 5 ) df_agg = df_small . group_by ( "species" ) . agg ( pl . col ( "sepal_width" ) . mean ()) print ( df_agg ) CsvReader · Available on feature csv l

> f = q . collect () LazyCsvReader · Available on feature csv let q = LazyCsvReader :: new ( "docs/data/iris.csv" ) . has_header ( true ) . finish () ? . filter ( col ( "sepal_length" ). gt ( lit ( 5 ))) . group_by ( vec! [ col ( "species" )]) . agg ([ col ( "sepal_width" ). mean ()]); let df = q . collect () ? ; println! ( "{}" , df ); These will significantly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call collect to inform Polars that you want to execute it. In the section on Lazy API we will go into more details on its implementation. Eager API In many cases the eager API is actually calling the lazy A

> Title: Lazy / eager API - Polars documentation
# Lazy / eager API. `Polars` supports two modes of operation: lazy and eager. In the eager API the query is executed immediately while in the lazy API the query is only evaluated once it is 'needed'. Deferring the execution to the last minute can have significant performance advantages that is why the Lazy API is preferred in most cases. Let us demonstrate this with an example:. read_csv("docs/data/iris.csv") df_small = df. col("sepal_length")> 5) df_agg = df_small. `CsvReader` · Available on feature csv. let  df  =  CsvReader from_path("docs/data/iris.csv")  . gt(5.0); let  df_small  =  df. filter(& mask) ?; let  df_agg  =  df_small  . In this example we use the eager API to:. 1. Read the iris dataset. 2. Filter the dataset based on sepal length. Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. * Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. * Projection pushdown: Select only the columns that are needed while reading the dataset, thus removing the need to load additional columns (e.g. petal length & petal width). scan_csv("docs/data/iris.csv"). `LazyCsvReader` · Available on feature csv. let  q  =  LazyCsvReader new("docs/data/iris.csv")  . These will significantly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call `collect` to inform `Polars` that you want to execute it. In the section on Lazy API we will go into more details on its implementation. In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. In general the lazy API should be preferred **unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like**.

**Claude's label:** `supported` (eager API preferred when interested in intermediate results or exploratory work)

**Van's label:** 


## x005: source [1] SHAP values via sparse Fourier representation

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** In the second stage, a closed-form formula can be introduced to compute SHAP values exactly using the Fourier representation, which linearizes the computation **into a simple summation and is amenable to parallelization** .

> resentations, exactly for trees and approximately for black-box models. **In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation**, that ``linearizes'' the computation **into a simple summation and is amenable to parallelization**. As the Fourier approximation is computed only once, our method enables amortized SHAP value computation, achieving significant speedups over existing methods and a tunable trade-off between efficiency and precision.
...
[2410.06300v3] SHAP values via sparse Fourier representation Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Machine Learning arXiv:2410.

> DF HTML (experimental) Abstract: SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. **In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation**, that ``linearizes'' the computation **into a simple summation and is amenable to parallelization**. As the F

> lues are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. **In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation**, that ``linearizes'' the computation **into a simple summation and is amenable to parallelization**. As the F

SHAP (SHapley Additive exPlanations) values are a widely used method f

> closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation **into a simple summation and is amenable to parallelization**. As the F

SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em ex

> a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation **into a simple summation and is amenable to parallelization**. As the Fourier approximation is computed only once, our method enables amortized SHAP value computation, achieving significant speedups over existing methods and a tunable trade-off between efficiency and precision. Comments: Published in 39th Conference on Neural Information Processing Systems (NeurIPS 2025) Subjects: Machine Learning (cs.LG) Cite as: arXiv:2410.06300 [cs.LG] (or arXiv:2410.06300v3 [cs.LG] for this version) https://doi.org/10.48550/arXiv.2410.06300 Focus to learn more arXiv-issued DOI 

> lue for arXiv's community? Learn more about arXivLabs . Which authors of this paper are endorsers? | Disable MathJax ( What is MathJax? )

SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. **In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation**

**Claude's label:** `supported` (second-stage closed-form formula, linearizes into a summation, parallelizable)

**Van's label:** 


## x049: source [1] LoRA vs QLoRA: Key Differences for LLM Fine-Tuning

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For a 7B model, LoRA typically requires ~16-24 GB, whereas QLoRA can bring this down to ~4-10 GB, a reduction of 60-75% , , , .

> hatGPT performance on the Vicuna benchmark after just 24 hours of training on a single GPU. LoRA vs QLoRA: Key Differences The LoRA vs QLoRA fine tuning decision comes down to a few measurable tradeoffs: | Dimension | LoRA | QLoRA | |---|---|---| | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | **| VRAM (7B model) | ~16-24 GB | ~4-10 GB |** | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | Where does the throughput penalty come from? On-

>  the whole thing and inject small, trainable rank-decomposition matrices into each layer. Take a weight matrix W of dimensions d x k. LoRA adds a parallel path through two smaller matrices: a "down-projection" A (r x k) and an "up-projection" B (d x r), where r is the rank, typically 16 to 64. The forward pass becomes: output = W*x + (B*A)*x Only A and B get trained. For a 7B-parameter model, that drops trainable parameters from billions to a few million, roughly 0.1-1% of the original count. What does that buy you? A 7B LoRA fine-tune needs around 16-24 GB of VRAM, compared to 56-120 GB for full fine-tuning. After training, you merge the adapter matrices back into the base weights (W' = W +

> at does that buy you? A 7B LoRA fine-tune needs around 16-24 GB of VRAM, compared to 56-120 GB for full fine-tuning. After training, you merge the adapter matrices back into the base weights (W' = W + B*A). One model, no architectural overhead. That's a concrete advantage over bottleneck adapter methods that bolt on extra sequential layers and slow down inference. LoRA dominates the ecosystem now. According to Hugging Face's analysis , 98.4% of all PEFT -based fine-tuned models on the Hub use LoRA. What QLoRA Adds QLoRA came from the University of Washington NLP group and was presented as an oral at NeurIPS 2023 . It builds directly on LoRA with three memory-focused innovations: 4-bit Normal

>  |---|---|---|---| | Trainable params | 100% | 0.1-1% | 0.1-1% | | VRAM (7B) | 56-120 GB | 16-24 GB | 4-10 GB | | Training cost (7B) | ~$322 (8x A100) | ~$13 (1x A10G) | ~$5-8 (1x T4/RTX) | | Checkpoint size | Full model (GBs) | Adapter only (MBs) | Adapter only (MBs) | | Quality ceiling | Highest | Near-full | Near-full | | Multi-task serving | Separate models | Swap adapters | Swap adapters | Cost figures come from Philipp Schmid's FLAN-T5-XXL benchmarks : a LoRA run on a single A10G cost approximately $13 and produced an 84 MB checkpoint, while full fine-tuning of the same model required 8x A100 40GB GPUs at approximately $322. QLoRA pushes costs lower still by fitting on cheaper GPU inst

> into one of the largest API marketplaces in the world. Thiel Fellow and Forbes 30 Under 30.

| Dimension | LoRA | QLoRA | --- | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | **| VRAM (7B model) | ~16-24 GB | ~4-10 GB |** | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | [...] When you're picking between LoRA and QLoRA for fine-tuning, the real question is simple: how much GPU memory do you have? LoRA (Low-Rank Adaptation) freezes pre-tr

> A (Low-Rank Adaptation) freezes pre-trained weights and trains small adapter matrices, cutting trainable parameters by up to 10,000x. QLoRA (Quantized LoRA) does the same thing but first compresses the frozen base model to 4-bit precision, **slashing VRAM requirements by another 4x**. A 65B-parameter model that would normally need a multi-GPU cluster fits on a single 48GB GPU. Both produce adapters that merge into the base model at inference time with zero added latency. In practice, the choice between LoRA and QLoRA boils down to hardware budget versus training throughput. This article covers the mechanics of each method, concrete memory and speed tradeoffs grounded in the original papers ( Hu 

> | Dimension | LoRA | QLoRA | --- | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | **| VRAM (7B model) | ~16-24 GB | ~4-10 GB |** | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | [...] When you're picking between LoRA and QLoRA for fine-tuning, the real question is simple: how much GPU memory do you have? LoRA (Low-Rank Adaptation) freezes pre-trained weights and trains small adapter matrices, cutting trainable parameters by up to 10,000x. QLoRA (Quantized LoRA) does the same thing but first compresses the frozen base model to 4-bit precision, **slashing VRAM requirements by another 4x**. A 65B-parameter model that would normally need a multi-GPU cluster fits on a single 48GB [...] ## What QLoRA Adds

QLoRA came from the University of Washington NLP group and was presented as an oral at NeurIPS 2023. It builds directly on LoRA with three memory-focused innovations:

4-bit NormalFloat (NF4) quantization. The frozen base model weights get quantized to a new 4-bit data type that's information-theoretically optimal for normally distributed weights. Values are normalized to [-1, 1] using quantile quantization.

**Claude's label:** `not_supported` (16-24 GB and 4-10 GB are in it; the 60-75% reduction is not)

**Van's label:** 


## x018: source [7] An Introduction to SHAP Values and Machine Learning Interpretability | DataCamp

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

> ### Local accuracy

**SHAP values add up to the difference between the expected model output and the actual output for a given input**. This means that SHAP values provide an accurate and local interpretation of the model's prediction for a given input.

### Missingness

SHAP values are zero for missing or irrelevant features for a prediction. This makes SHAP values robust to missing data and ensures that irrelevant features do not distort the interpretation.

### Consistency [...] SHAP values are based on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative imp

> ased on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative impact. The magnitude is a measure of how strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?



>  strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?

Learn how to work with LLMs in Python right in your browser

Start Now

## SHAP Values in Machine Learning

SHAP values are a common way of getting a consistent and objective explanation of how each feature impacts the model's prediction.

> ### Local accuracy

**SHAP values add up to the difference between the expected model output and the actual output for a given input**. This means that SHAP values provide an accurate and local interpretation of the model's prediction for a given input.

### Missingness

SHAP values are zero for missing or irrelevant features for a prediction. This makes SHAP values robust to missing data and ensures that irrelevant features do not distort the interpretation.

### Consistency [...] SHAP values are based on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative impact. The magnitude is a measure of how strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?

Learn how to work with LLMs in Python right in your browser

Start Now

## SHAP Values in Machine Learning

SHAP values are a common way of getting a consistent and objective explanation of how each feature impacts the model's prediction.

**Claude's label:** `not_supported` (meta remark about other sources; not stated here)

**Van's label:** 


## x042: source [14] BM25 ranking - Practice - AI Engineering from Scratch

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** The two critical parameters that control BM25's behavior are `k1` and `b` .

> BM25 ranking - Practice - AI Engineering from Scratch Skip to content Problem BM25 is the standard ranking function for keyword search. It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. Hybrid retrieval pipelines run BM25 next to a dense vector search. Task Write three functions. The documents and the query are lists of tokens that are already tokenized. idf(corpus, term) returns the inverse document frequency of one term. **bm25_scores(corpus, query, k1=1.5, b=0.75)** returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the hig

> ory, install numpy and run the same checks in a terminal: bash Copy python3 scripts/practice/run.py bm25 my_answer.py python3 scripts/practice/run.py bm25 my_answer.py --examples Start my_answer.py from starter.py . Your code Python loads on the first run Reset Run Submit import math from collections import Counter import numpy as np def idf(corpus, term): raise NotImplementedError def **bm25_scores(corpus, query, k1=1.5, b=0.75)**: raise NotImplementedError def rank(corpus, query, top_k, k1=1.5, b=0.75): raise NotImplementedError Your code is saved in this browser as you type. On a phone you can read and edit the code, but the checks are easier to use on a desktop. Keyboard shortcuts Ctrl Enter

> 0.75): raise NotImplementedError Your code is saved in this browser as you type. On a phone you can read and edit the code, but the checks are easier to use on a desktop. Keyboard shortcuts Ctrl Enter Run the examples Ctrl Shift Enter Submit Tab / Shift Tab Indent or outdent the lines Esc then Tab Move the focus out of the editor Alt H Show the next hint On a Mac, use Cmd in place of Ctrl . Select Run to check the examples, or Submit to run every check.

It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, 

> contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `**bm25_scores(corpus, query, k1=1.5, b=0.75)**` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over

> rm. **bm25_scores(corpus, query, k1=1.5, b=0.75)** returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. Use this idf: \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right) Let f(t, d) be the number of times t occurs in document d . Let |d| be the number of tokens in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \le

> in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \left(1 - b + b \frac{|d|}{\mathrm{avgdl}}\right)} The sum runs over the query list. A term that occurs twice in the query adds its weight twice. A term with f(t, d) = 0 adds nothing. Tie rule: rank sorts the scores from high to low. When two documents have the same score, the document with the lower index comes first. Input and output Name Type Shape Meaning corpus list of lists of str N documents the tokens of each document query list of str any length the query tokens, repeats allowed term str s

> It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `**bm25_scores(corpus, query, k1=1.5, b=0.75)**` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is. | `corpus` | list of lists of str | `N` documents | the tokens of each document |.

**Claude's label:** `supported` (formula and functions take k1 and b as the parameters)

**Van's label:** 


## x021: source [12] Issue #85 - Advanced Retrieval Strategies: HyDE

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Traditional dense retrieval methods can struggle when there is a significant "semantic gap" between short, informal user queries and longer, well-structured documents in a knowledge base .

> irst transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. [...] HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: **the disparity between short, potentially informal user queries and longer, well-structured documents**. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference betwe

> mal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. The power of HyDE lies in its ability to bridge the gap between query and document spaces. When a user submits a query, HyDE first transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. 🎉 15-Day Free Subscription Giveaway! 🎉 We love giving back to our 

> ormats before performing retrieval. In the past, we've explored other advanced retrieval strategies . You can review them here: Issue #66 - Advanced Retrieval Strategies: Query Translation I David Andrés · July 20, 2024 Read full story Issue #70 - Advanced Retrieval Strategies: Query Translation II David Andrés · August 25, 2024 Read full story Understanding HyDE HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: **the disparity between short, potentially informal user queries and longer, well-structured documents**. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for re

> g entirely in the document-document embedding space, this approach leverages the enriched context and semantic depth of the hypothetical document embeddings, yielding better alignment with the corpus compared to direct query-to-document matching . Retrieval Results: Based on the similarity scores, the system retrieves the most relevant documents from the corpus . The use of hypothetical documents as intermediaries bridges potential semantic gaps between the user’s query and the corpus content, significantly enhancing retrieval performance, particularly for complex or ambiguous queries . Each step builds on the previous one to ensure that the final results are both accurate and contextually r

> val Augmented Generation (RAG) systems: **the disparity between short, potentially informal user queries and longer, well-structured documents**. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference between queries and documents, potentially improving retrieval accuracy. The technique is also relatively simple to implement, requiring only a few additional LLM calls per query. By generating multiple hypothetical documents per query, it can capture different aspects of the information need, leading to more robust retrieval.

> when working with embedding models trained through contrastive learning on document-document pairs. These models, which learn to distinguish between semantically similar and dissimilar texts, benefit from HyDE's document-like query representations. It's especially useful when dealing with specialized domains that differ significantly from typical datasets that retrievers are trained on. In these cases, HyDE can help bridge the domain gap between queries and documents. HyDE can also be beneficial when your retrieval performance metrics, such as recall, aren't meeting expectations. By generating multiple hypothetical documents for each query, HyDE can capture different aspects of the informati

> The power of HyDE lies in its ability to bridge the gap between query and document spaces. When a user submits a query, HyDE first transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. [...] HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: **the disparity between short, potentially informal user queries and longer, well-structured documents**. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference between queries and documents, potentially improving retrieval accuracy. The technique is also relatively simple to implement, requiring only a few additional LLM calls per query. By generating multiple hypothetical documents per query, it can capture different aspects of the information need, leading to more robust retrieval.

**Claude's label:** `supported` (disparity between short informal queries and longer well-structured documents)

**Van's label:** 


## x035: source [1] Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** Multi-threaded Performance: For CPU-bound applications designed with threading in mind, free-threaded Python can scale near-linearly, leading to substantial speedups and full utilization of multi-core hardware , , , , .

>  Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code. It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779). Single-threaded performance is 5-10% slower, but **multi-threaded CPU-bound work scales near-linearly**. Use sys._is_gil_enabled() to check your build and install free-threaded builds with the 't' suffix. Not all libraries are compatible yet; test thoroughly before adopting. Code Examples python import sys import threading import time def cpu_task (): total = 0 for i in range ( 10_000_000 ): total += i return total # Single-threaded timing start = time.perf_counter() for _ in range ( 4 ): c

> _time :.2f } s" ) print ( f "Parallel: { parallel_time :.2f } s" ) print ( f "Speedup: { serial_time / parallel_time :.2f } x" ) ✓ Completed

Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code.
 It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779).
 Single-threaded performance is 5-10% slower, but **multi-threaded CPU-bound work scales near-linearly**.
 Use `sys._is_gil_enabled()` to check your build and install free-threaded builds with the 't' suffix. [...] ### Key Concepts

 Free-threading: A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for P

> Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza Introduction Free-threaded Python (PEP 703, PEP 779) is the most significant change to CPython's execution model in decades: it removes the Global Interpreter Lock, allowing multiple OS threads to execute Python bytecode truly in parallel. This lesson covers what free-threading is, how it evolved, its performance characteristics, and how to check whether your Python build supports it. Key Concepts Free-threading : A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for Python code. PEP 703 : The proposal to make the GIL optional in CPython, first implemented experimentally in 

> ey had to use multiprocessing (with its serialization overhead and memory duplication) or rewrite hot loops in C. With free-threaded Python, they can use plain threading.Thread to distribute computation across all cores, getting near-linear speedup without changing their data structures or serializing arguments. Deep Dive The Evolution Python 3.13 : Experimental free-threading support (PEP 703) Python 3.14 : Officially supported (PEP 779), performance penalty reduced to 5-10% on single-threaded code Performance Characteristics Scenario GIL Python Free-Threaded Single-threaded Baseline ~5-10% slower (improved in 3.14) Multi-threaded CPU No speedup Near-linear scaling Multi-threaded I/O Good S

> code Performance Characteristics Scenario GIL Python Free-Threaded Single-threaded Baseline ~5-10% slower (improved in 3.14) Multi-threaded CPU No speedup Near-linear scaling Multi-threaded I/O Good Similar Checking Your Build python import sys # Check if free-threading is available if hasattr (sys, '_is_gil_enabled' ): if sys._is_gil_enabled(): print ( "GIL is enabled" ) else : print ( "Free-threaded mode!" ) else : print ( "Standard GIL Python" ) # Python version info print (sys.version) # Shows 't' suffix for free-threaded Installing Free-Threaded Python bash # Using pyenv pyenv install 3.13t # 't' suffix for free-threaded # Using conda conda create -n freethreaded python= 3.13 python_abi

> s and third-party libraries were written assuming the GIL. They may crash or produce incorrect results until they are updated for free-threading. Best Practices Test with both GIL and free-threaded builds — Run your test suite on both builds to catch thread-safety issues that were hidden by the GIL. Use sys._is_gil_enabled() for conditional behavior — When writing library code that must work on both builds, check the GIL status at runtime to choose the appropriate strategy. Summary Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code. It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (P

> Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code.
 It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779).
 Single-threaded performance is 5-10% slower, but **multi-threaded CPU-bound work scales near-linearly**.
 Use `sys._is_gil_enabled()` to check your build and install free-threaded builds with the 't' suffix. [...] ### Key Concepts

 Free-threading: A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for Python code.
 PEP 703: The proposal to make the GIL optional in CPython, first implemented experimentally in Python 3.13.
 PEP 779: The acceptance of free-threading as officially supported in Python 3.14.
 't' suffix: Free-threaded Python builds are identified by a 't' in their version string (e.g., `3.13t`).

### Real World Context [...] # Understanding Free-Threading

+15 Mana ✨

PEP 703 — Making the GIL Optional(DOCUMENTATION)

### Introduction

Free-threaded Python (PEP 703, PEP 779) is the most significant change to CPython's execution model in decades: it removes the Global Interpreter Lock, allowing multiple OS threads to execute Python bytecode truly in parallel. This lesson covers what free-threading is, how it evolved, its performance characteristics, and how to check whether your Python build supports it.

**Claude's label:** `supported` (multi-threaded CPU-bound work scales near-linearly)

**Van's label:** 


## x052: source [1] What’s new in Python 3.15 — Python 3.15.2 documentation

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** It is important to note that while Source suggests Python 3.14.x is the "latest stable Python release that includes official installers" in 2026, this statement contradicts the explicit claim in Source that Python 3.15 is the "latest stable release" with a 2026 publication date .

>  release schedule

## Summary – Release highlights¶ [...] 64-bit builds using Visual Studio 2026 (MSVC 18) may now use the new tail-calling interpreter. Results on Visual Studio 18.1.1 report between 15-20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] **Python 3.15 is the latest stable release of the Python programming language**, with a mix of changes to the language, the implementation, a

> What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hugo van Kemenade This article explains the new features in Python 3.15, compared to 3.14. Python 3.15 was released on 9 October 2026. For full details, see the changelog . See also PEP 790 – Python 3.15 release schedule Summary – Release highlights ¶ **Python 3.15 is the latest stable release of the Python programming language**, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports 

>  store has removed trust. (Contributed by Christian Heimes in gh-160040 for CVE 2026-115557 .) Table of Contents What’s new in Python 3.15 Summary – Release highlights New features PEP 810 : Explicit lazy imports PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 799 : A dedicated profiling package Tachyon: High-frequency statistical sampling profiler PEP 831 : Frame pointers enabled by default PEP 798 : Unpacking in comprehensions PEP 829 : Package startup configuration files PEP 803 : Stable ABI for free-threaded builds PEP 788 : Protecting the C API from interpreter finalization Improved error messages Other language changes Default interactive shell New modul

> 20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] **Python 3.15 is the latest stable release of the Python programming language**, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds.

> hon 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports , frozendict and sentinel builtins, UTF-8 as the default encoding , unpacking in comprehensions , and a stable ABI for free-threaded builds . The library changes include a new profiling package with Tachyon , a high-frequency statistical sampling profiler, more color in command-line output, as well as the usual deprecations and removals, and improvements in user-friendliness and correctness. This article doesn’t attempt to provide a complete specification of all new features, but instead gives a

>  the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> ### Navigation

 index
 modules |
 next |
 previous |
 Python »
 3.15.2 documentation »
 What’s New in Python »
 What’s new in Python 3.15
 |
 |

# What’s new in Python 3.15¶

Editor:
:   Hugo van Kemenade

This article explains the new features in Python 3.15, compared to 3.14. Python 3.15 was released on 9 October 2026. For full details, see the changelog.

See also

PEP 790 – Python 3.15 release schedule

## Summary – Release highlights¶ [...] 64-bit builds using Visual Studio 2026 (MSVC 18) may now use the new tail-calling interpreter. Results on Visual Studio 18.1.1 report between 15-20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] **Python 3.15 is the latest stable release of the Python programming language**, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds.

**Claude's label:** `not_supported` (meta remark about two sources contradicting; not stated here)

**Van's label:** 


## x023: source [14] The 6 Pillars of the AWS Well-Architected Framework (Tutorial)

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Examples & Practices: Deploying applications across multiple AWS Availability Zones, taking automatic backups, scaling horizontally to increase availability using services like Auto Scaling, Route 53 for DNS-level failover, and Elastic Load Balancing , , .

> e access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26] and let demand drive capacity automatically. Five, manage change and automation. Use system changes, patches,
[6:33] config updates, deployments. They should all flow through automated pipelines, not manual interventions. The key services for implementing this are one
[6:41] cloudatch for monitoring, **autoscaling for dynamic capacity, route 53 for DNS level failover, elastic load balancing**,

> The 6 Pillars of the AWS Well-Architected Framework (Tutorial) - YouTube About Press Copyright Contact us Creators Advertise Developers Terms Privacy Policy & Safety How YouTube works Test new features NFL Sunday Ticket © 2026 Google LLC

[9:13] The key design principles here are number one, implementing cloud financial management. Create a culture where the team understands and cares about cloud
[9:21] costs using things like advis cost explorer and budgets to track and forecast spenting spending. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual dema

> ng. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual demand. Three, [...] [4:14] Your data, your IM policies, your encryption. So some key design principles are number one, you got to implement a strong identity foundation.
[4:21] Apply lease privilege access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26

> [9:13] The key design principles here are number one, implementing cloud financial management. Create a culture where the team understands and cares about cloud
[9:21] costs using things like advis cost explorer and budgets to track and forecast spenting spending. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual demand. Three, [...] [4:14] Your data, your IM policies, your encryption. So some key design principles are number one, you got to implement a strong identity foundation.
[4:21] Apply lease privilege access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26] and let demand drive capacity automatically. Five, manage change and automation. Use system changes, patches,
[6:33] config updates, deployments. They should all flow through automated pipelines, not manual interventions. The key services for implementing this are one
[6:41] cloudatch for monitoring, **autoscaling for dynamic capacity, route 53 for DNS level failover, elastic load balancing**,

**Claude's label:** `not_supported` (Auto Scaling, Route 53, ELB are in it; multiple AZs, automatic backups, horizontal scaling are not)

**Van's label:** 


## x025: source [7] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By exploiting the asymmetric GPU memory hierarchy, FlashAttention achieves significant memory saving, changing the memory complexity from quadratic to linear , .

> erimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. **FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic)** and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly a

> igh-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. **FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic)** and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitio

> ention-2 reaches training speed of up to 225 TFLOPs/s per A100 GPU (72\% model FLOPs utilization).
...
erimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. **FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic)** and runtime speedup (2-4$\times$

> ease quadratically in the sequence length. **FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic)** and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly a
...
to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning between

> to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning between different thread blocks and warps on the GPU, causing either low-occupancy or unnecessary shared memory reads/writes. We propose FlashAttention-2, with better work partitioning to address these issues. In particular, we (1) tweak the algorithm to reduce the number of non-matmul FLOPs (2) parallelize the at

> imental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image

Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant 

**Claude's label:** `supported` (asymmetric memory hierarchy, linear instead of quadratic memory)

**Van's label:** 


## x048: source [6] FlashAttention | LLM Inference Handbook

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By implementing these techniques, FlashAttention achieves substantial speedups (2-4x for FlashAttention-1, up to 3x faster for FlashAttention-2 over previous FlashAttention, and 1.5-2.0x faster for FlashAttention-3 with FP16) .

> architectures that support long context FlashAttention version comparison ​ The main FlashAttention line now has 4 major versions. Below is a side-by-side comparison that explains how the algorithm has evolved across versions. Version Year Key Improvements Performance Notes FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix **2–4× faster attention**, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation) FlashAttention-2 2023 Better parallelism and work partitioning across warps; reduced non-matmul FLOPs **2× faster than FA-1**, especially on long 

> ractical long-context; exact attention (no approximation) FlashAttention-2 2023 Better parallelism and work partitioning across warps; reduced non-matmul FLOPs **2× faster than FA-1**, especially on long sequences Powers many long-context LLMs; widely integrated in inference/training frameworks FlashAttention-3 2024 Tensor core acceleration (FP8/BF16); optimized for Hopper GPUs (e.g., H100) **Up to 2× faster than FA-2** and 740 TFLOPS on H100 (75% util); reduced FP8 numerical error by 2.6× Leverages Hopper asynchronous execution and warp specialization. Many frameworks still upgrade from FA-2 first FlashAttention-4 2026 Fully asynchronous MMA, larger tiles, software-emulated exponentials, conditiona

> cuments a separate CuTeDSL package: pip install flash-attn-4 On CUDA 13, the repository recommends: pip install "flash-attn-4[cu13]" The FA4 API is exposed through flash_attn.cute : from flash_attn . cute import flash_attn_func out = flash_attn_func ( q , k , v , causal = True ) Check the current FlashAttention repository before relying on it in production, because the FA4 package and framework integrations are moving quickly. Additional resources ​ FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision FlashAtte

> t Attention with IO-Awareness FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision FlashAttention-4: Algorithm and Kernel Pipelining Co-Design for Asymmetric Hardware Scaling Official FlashAttention repository Edit this page Why attention is slow in the first place How does FlashAttention work? The benefits of FlashAttention FlashAttention version comparison How to use FlashAttention Additional resources

For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to

> ional resources

For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to never materialize the full attention matrix in HBM. Instead, it uses two key
techniques:

Simply put, FlashAttention makes the attention computation more efficient. It
reorganizes the work so the GPU spends less time waiting on memory and more time
doing actual computation. [...] | Version Year Key Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled 

>  Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix **2–4× faster attention**, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation)|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  --- [...] FlashAttention is a kernel-level optimization. The gains come from how the
attention computation itself executes on the GPU, including how data moves
between HBM and SRAM, how the work is tiled, and how operations

> For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to never materialize the full attention matrix in HBM. Instead, it uses two key
techniques:

Simply put, FlashAttention makes the attention computation more efficient. It
reorganizes the work so the GPU spends less time waiting on memory and more time
doing actual computation. [...] | Version Year Key Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix **2–4× faster attention**, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation)|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  --- [...] FlashAttention is a kernel-level optimization. The gains come from how the
attention computation itself executes on the GPU, including how data moves
between HBM and SRAM, how the work is tiled, and how operations are fused into
a single kernel. That's why this page lives in the Kernel Optimization chapter.
For techniques at the serving layer, see
Inference Optimization.

## Why attention is slow in the first place​

**Claude's label:** `not_supported` (FA-1 2-4x is in it; source gives FA-2 2x and FA-3 up to 2x, not 3x and 1.5-2.0x)

**Van's label:** 


## x016: source [17] Advanced RAG: Comparing GraphRAG, Corrective RAG, and Self-RAG

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Furthermore, the claim in one source that Self-RAG "requires significant work to build the knowledge graph" or that it's "only as good as the connections you have taught it to recognize" seems to conflate Self-RAG with other advanced RAG patterns like Graph RAG, which explicitly deal with structured knowledge , .

> You know how I know? Because I’ve seen the wreckage. The endless loading spinners. The politely worded nonsense it spits out. The outright lies.

Let’s be honest. Basic Retrieval-Augmented Generation is a fantastic demo and a terrible production strategy. It’s like giving a calculator to someone who doesn’t understand math. You’ll get an answer, sure. But you’ll have no idea if it’s right, and you won’t know _why_ it’s wrong when it inevitably blows up in your face. [...] Self Rag

# Advanced RAG: Comparing GraphRAG, Corrective RAG, and Self-RAG

Image 3: Abduldattijo

Abduldattijo

Follow

6 min read

·

Oct 5, 2025

[](

33

[](

[](

Listen

Share

## You’re Doing RAG Wrong. Let’s Talk About a Real Production System.

Stop. Just… stop. [...] Stop. Just… stop.

I see you. You’ve downloaded the latest `llamaindex` package, shoved a folder full of PDFs into a vector database, and now you’re showing off your little RAG demo that can answer questions about last year’s marketing reports. Cute. It's a parlor trick. A weekend project. It is absolutely, positively, not going to survive contact with the real world.

**Claude's label:** `not_supported` (meta remark about another source; not stated here); nothing in these passages bears on it

**Van's label:** 


## x002: source [6] Difference in different quantization methods · ggml-org/llama.cpp ...

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Q5\_K\_M is described as "medium, low quality loss - recommended" .

> ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - **medium, low quality loss - legacy, prefer using Q5_K_M** 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua

> er using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high quality loss 12 or Q3_K_M : 3.06G, +0.2437 ppl @ 7B - very small, very high quality loss 13 or Q3_K_L : 3.35G, +0.1803 ppl @ 7B - small, substantial quality loss 15 or Q4_K : alias for Q4_K_M 14 or Q4_K_S : 3.56G, +0.1149 ppl @ 7B - small, significant quality loss 15 or Q4_K_M : 3.80G, +0.0535 ppl @ 7B - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - larg

>  - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or **Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss** - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

> y loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - **medium, low quality loss - legacy, prefer using Q5_K_M** 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high quality
...
ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substanti

> ts a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - **medium, low quality loss - legacy, prefer using Q5_K_M** 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua
...
his question because the q8_0 version almost takes up as much space as the f16 

> und here: #1684 View full answer Replies: 4 comments · 10 replies Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply edited Uh oh! There was an error while loading. Please reload
...
 - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or **Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss** - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extre

**Claude's label:** `not_supported` (source gives that phrase for Q5_1; Q5_K_M is "large, very low quality loss - recommended")

**Van's label:** 


## x030: source [2] Advanced HPA in Kubernetes

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** Another example: 8 pods averaging 70% usage with a 60% target yields `ceil(8 * (70/60)) = **ceil(9.33) = 10**` desired replicas .

> oo low or too high. Let’s go over an example first. I know it is simple math but we will dive into the philosophy of the formula and we need an example first. Let’s say we have an HPA configuration with a **target CPU usage of 60%**, a minimum pod count of 5 and a maximum pod count of 14. Current deployment status is : **8 pods averaging %70 usage**. desiredReplicas = ceil[8*(70/60)] = **ceil(9.33) = 10** This is what’s happening under the hood Control loop checks HPA usage with a period controlled by the controller manager's “--horizontal-pod-autoscaler-sync-period” flag (with a default value of 15 seconds). Calculation above happens. If “currentMetricValue/desiredMetricValue” is too close to 1, scalin

> Value )]

What does this mean? Let’s break it down!

desiredReplicas: Replica count that will be sent to the controller after calculations.

ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13.

currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. [...] Let’s say we have an HPA configuration with a **target CPU usage of 60%**, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: **8 pods averaging %70 usage**.

desiredReplicas = ceil[8\(70/60)] = **ceil(9.33) = 10**

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     


> value for scaling down operations, 0% for the scaling up operations. Pod metrics are skipped after the pod starts. This period can be set by the “--horizontal-pod-autoscaler-cpu-initialization-period” flag (with a default value of 300 seconds). Example Let’s say we have an HPA configuration with a **target CPU usage of 60%**, a minimum pod count of 12 and a maximum pod count of 16. Current deployment status is : There are 14 total pods. 10 pods averaging %85 usage. 2 pods are failing. 2 pods are ready but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.

> Let’s say we have an HPA configuration with a **target CPU usage of 60%**, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: **8 pods averaging %70 usage**.

desiredReplicas = ceil[8\(70/60)] = **ceil(9.33) = 10**

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     
   desiredReplicas = ceil[10\(85/60)] = ceil(14.16) = 15 > 14
2. It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in.
3. Failed pods and not ready pods are always 0% of the desired value.  
     
   Now average is [(10\85)+(2\0)]/12.

> dy but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.16) = 15 > 14 It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in. Failed pods and not ready pods are always 0% of the desired value. Now average is [(10*85)+(2*0)]/12 . Pods that have been ready but missing metrics are considered at desired usage for scaling up operations (Note that this is also 0% for scaling down operations). Now average is [(10*85)+(2*0)+(2*60)]/14 = 69.

> ics like thread-count. Although those fundamental functions serve most use-cases, if we are aware of what can be done more with HPA, we can find better solutions for our problems. Let’s start with internals HPA has an algorithm that looks like this: desiredReplicas = ceil[currentReplicas * ( currentMetricValue / desiredMetricValue )] What does this mean? Let’s break it down! desiredReplicas: Replica count that will be sent to the controller after calculations. ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13. currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. currentMetricValue: Current

> desiredReplicas = ceil[currentReplicas \ ( currentMetricValue / desiredMetricValue )]

What does this mean? Let’s break it down!

desiredReplicas: Replica count that will be sent to the controller after calculations.

ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13.

currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. [...] Let’s say we have an HPA configuration with a **target CPU usage of 60%**, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: **8 pods averaging %70 usage**.

desiredReplicas = ceil[8\(70/60)] = **ceil(9.33) = 10**

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     
   desiredReplicas = ceil[10\(85/60)] = ceil(14.16) = 15 > 14
2. It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in.
3. Failed pods and not ready pods are always 0% of the desired value.  
     
   Now average is [(10\85)+(2\0)]/12.

**Claude's label:** `supported` (same worked example: ceil(8*(70/60)) = ceil(9.33) = 10)

**Van's label:** 


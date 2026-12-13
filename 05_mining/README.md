# Stage 5: Data Mining

## Purpose
Apply two data mining techniques to answer the business problem: which
orders are likely to be late, and which types of orders have high delays.

## Input
- File: orders_features.csv (created in Stage 4, EDA)
- Download link: [Google Drive link]
- Put the file at: ../04_eda/outputs/orders_features.csv
- 96,203 delivered orders, January 2017 to August 2018

## Technique 1: Classification (predict late orders)
- Target: is_late (1 = delivered after the estimated date)
- Features: only information known at purchase time (state, region,
  seller state, same state, distance, weight, estimated days, price,
  freight, number of items and sellers, hour, day, weekend, category)
- Not used: delivery date, delay days, and review score, because they
  are only known after delivery (data leakage)
- Split by time: train = Jan 2017 to May 2018 (77,600 orders),
  test = Jun 2018 to Aug 2018 (18,603 orders)
- Models: Logistic Regression, Random Forest, HistGradientBoosting
- Metrics: precision, recall, F1, PR-AUC, ROC-AUC, confusion matrix
  (accuracy is shown but not used to choose the model)

### Results (test set)
| Model | Precision | Recall | F1 | PR-AUC | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| Logistic Regression | 0.0594 | 0.8080 | 0.1106 | 0.0794 | 0.6955 |
| Random Forest | 0.0366 | 0.3229 | 0.0658 | 0.0451 | 0.5214 |
| HistGradientBoosting | 0.1111 | 0.0015 | 0.0029 | 0.0546 | 0.6138 |

Best model: Logistic Regression, chosen by PR-AUC (0.0794, about 2.2 times
the 0.036 expected from random ranking). It catches 81% of late orders, but
only about 6% of the orders it flags are actually late.

### Interpretation
- Only about 4% to 8% of orders are late, so accuracy is misleading.
  A model that predicts "not late" for every order is 96% accurate.
- The late rate drops from 7.55% in training to 3.61% in testing, which
  makes the test results lower.
- Performance is modest. Purchase-time information alone cannot fully
  predict delays. Logistic Regression ranks risky orders better than random,
  while Random Forest is close to random on the test period.
- HistGradientBoosting has 96% accuracy but finds only 1 of 672 late orders
  at the 0.5 threshold.

## Technique 2: Clustering (group orders by shipping profile)
- Features: distance, weight, estimated days, price, freight, items,
  sellers
- Method: K-Means after standardizing the features
- k tested: 2 to 5, compared by inertia and silhouette score
- Chosen k = 3. k = 2 had a higher silhouette score but only separated
  a small group (6,562) of heavy, expensive orders, so it was not useful.
- The late rate is not used to build clusters. It is only used to
  describe them afterward.

### Clusters (k = 3)
| Cluster | Orders | Avg distance (km) | Avg weight (g) | Late rate | Description |
| --- | --- | --- | --- | --- | --- |
| 0 | 66,291 | 337 | 1,712 | 6.4% | Short-distance, light orders |
| 1 | 25,298 | 1,286 | 2,207 | 8.0% | Long-distance orders |
| 2 | 4,614 | 641 | 13,054 | 6.2% | Small group of heavy, expensive, multi-item orders |

Key finding: the long-distance cluster has a higher late rate (8.0%) than
the short-distance cluster (6.4%).

## How to run
1. Install: pip install -r requirements.txt
2. Download orders_features.csv from the link above.
3. Run classification.ipynb then clustering.ipynb from top to bottom.

## Limitations
- The model uses only purchase-time information.
- Late orders are rare, so the data is imbalanced.
- Clusters describe orders, not customers or sellers.
- Distance is missing for 536 orders and was filled with the median.

## Reconciliation
The main figures (96,203 delivered orders, 6.79% late rate, 13.18 million
revenue) are identical in the warehouse, the EDA, and the dashboards. Small
differences in other values come from rounding and from filling missing
distance values with the median.

# Demand Forecasting Assignment

## Overview

This repository contains a comprehensive demand forecasting solution designed to predict sales quantities while optimizing inventory management and profitability. The project implements a multi-pattern approach to handle different demand behaviors in retail environments.

## Project Summary

![Summary](cj_summary.jpg)

![Project Architecture](cj_assignment_figma.jpg)

## Thought Process & Methodology

### 1. **Data Understanding & Exploration** ([0-basic_data_stat.ipynb](0-basic_data_stat.ipynb))

- Initial data exploration and statistical analysis
- Understanding data structure, distributions, and basic characteristics
- Identifying data quality issues and missing values

### 2. **Sales Pattern Analysis** ([1-eda_sales_pattern.ipynb](1-eda_sales_pattern.ipynb))

The core insight of this project lies in recognizing that **not all products behave the same**. Through extensive exploratory data analysis:

- **Time-Series Clustering**: Used K-means clustering with time-series features to identify distinct demand patterns
- **Pattern Classification**: Discovered 4 distinct clusters representing different sales behaviors:
  - Smooth/Regular patterns - consistent demand
  - Erratic patterns - high variability, unpredictable spikes
  - Intermittent patterns - frequent zero sales with occasional demand
  - Lumpy patterns - combination of erratic and intermittent
- **Feature Engineering**: Analyzed impact of:
  - Store-level characteristics
  - Product (SKU) characteristics  
  - Event types and their influence on demand
  - Temporal features (day of week, month, seasonality)

### 3. **Baseline Establishment** ([2-baseline.ipynb](2-baseline.ipynb))

- Implemented simple baseline models (moving averages 7 days)
- Established benchmark metrics for comparison
- Created backtest simulation framework considering:
  - Inventory costs per unit per day
  - Profit margins
  - FIFO inventory management
  - Lost sales and stock-outs

### 4. **Base Model Concepts** ([3-1-basemodel_concept.ipynb](3-1-basemodel_concept.ipynb))

- fit sine wave + promotional effect (smooth, erratic)
- drop forecast ratio from intemittent level (intermittent, lumpy)

### 5. **Base Model Evaluation** ([3-2-basemodel_eval.ipynb](3-2-basemodel_eval.ipynb))

- bring the basemodel concepts to forecast all keys and eval

### 6. ML-based using Nixtla library for Erratic, Intermittent, Lumpy

#### [4-1-model_erratic.ipynb](4-1-model_erratic.ipynb) - Erratic

#### [4-2-model_intermittent.ipynb](4-2-model_intermittent.ipynb) - Intermittent

#### [4-3-model_lumpy.ipynb](4-3-model_lumpy.ipynb) - Lumpy

### 7. **Error Analysis & Refinement** ([5-error_analysis.ipynb](5-error_analysis.ipynb))

- sample least value in each cluster and plot backtesting result
- identify weaknesses and recommendation

## Core Components

### `backtest.py`

A sophisticated backtesting framework that simulates real inventory operations:

- **FIFO Inventory Management**: First-in-first-out tracking
- **Cost Modeling**: Inventory holding costs and profit calculations
- **Business Metrics**:
  - Lost Sales (opportunity cost)
  - Inventory Age tracking
  - Estimated Profit/Cost per forecast scenario
- **Realistic Constraints**: Shelf life, reorder policies, demand fulfillment

## Notebooks Execution Order

1. `0-basic_data_stat.ipynb` - Data exploration
2. `1-eda_sales_pattern.ipynb` - Pattern discovery and clustering
3. `2-baseline.ipynb` - Baseline models and backtesting setup
4. `3-1-basemodel_concept.ipynb` - Model experimentation
5. `3-2-basemodel_eval.ipynb` - Model evaluation
6. `4-1-model_erratic.ipynb` - Erratic pattern models
7. `4-2-model_intermittent.ipynb` - Intermittent pattern models
8. `4-3-model_lumpy.ipynb` - Lumpy pattern models
9. `5-error_analysis.ipynb` - Error analysis

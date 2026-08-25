# 🐦 Bird Species Observation Analysis

## Project Overview

This project presents an end-to-end analysis of bird monitoring data collected across **Forest and Grassland ecosystems**.

The objective is to evaluate bird diversity, habitat-level differences, temporal and spatial patterns, environmental associations, observation characteristics, and ecological community structure using a structured data-analysis workflow.

The project combines **data cleaning, exploratory data analysis (EDA), ecological diversity metrics, statistical summaries, and professional data visualization** to generate meaningful biodiversity insights.

---

## Objectives

The major objectives of this project are to:

- Clean and preprocess Forest and Grassland bird-monitoring datasets.
- Compare species richness across habitats.
- Identify shared and habitat-specific species.
- Analyze temporal observation patterns.
- Evaluate spatial variation across monitoring units.
- Examine associations with temperature, humidity, sky, and wind conditions.
- Analyze bird detection and observation characteristics.
- Perform Univariate, Bivariate, and Multivariate analysis.
- Measure ecological diversity and community evenness.
- Evaluate species dominance and frequency structure.
- Develop an interactive analytical dashboard.

---

## Dataset

The analysis uses two primary monitoring datasets:

- **Forest Bird Monitoring Data**
- **Grassland Bird Monitoring Data**

The datasets contain information related to:

- Bird species
- Observation date
- Administrative units
- Monitoring plots
- Temperature
- Humidity
- Sky conditions
- Wind conditions
- Detection distance
- Identification method
- Flyover observations
- Recorded sex classifications

---

## Project Workflow

```text
Raw Data
   │
   ▼
Data Loading
   │
   ▼
Data Cleaning & Validation
   │
   ▼
Feature Engineering
   │
   ▼
Exploratory Data Analysis
   │
   ├── Univariate Analysis
   ├── Bivariate Analysis
   └── Multivariate Analysis
   │
   ▼
Ecological Diversity Analysis
   │
   ▼
Professional Visualization
   │
   ▼
Interactive Dashboard
   │
   ▼
Insights & Recommendations
```

---

## Key Analysis Areas

### 1. Species Richness

Species richness was calculated to compare the total number of unique bird species recorded in Forest and Grassland habitats.

### 2. Habitat Similarity

Species overlap was evaluated using the **Jaccard Similarity Index** to quantify similarity in recorded species composition.

### 3. Temporal Analysis

Observation patterns were examined across the available monitoring months to identify changes in observation frequency and monthly species richness.

### 4. Spatial Analysis

Administrative units and monitoring plots were analyzed to evaluate spatial differences in observation volume and recorded species richness.

### 5. Environmental Analysis

Bird observations were evaluated across:

- Temperature
- Humidity
- Sky conditions
- Wind conditions

Both individual and combined environmental relationships were explored.

### 6. Observation & Detection Analysis

The project evaluates:

- Identification methods
- Flyover observations
- Detection distance
- Sex-classification completeness

### 7. Ecological Diversity

Community diversity was evaluated using:

- **Shannon Diversity Index**
- **Simpson Diversity Index**
- **Pielou's Evenness**

### 8. Rank-Abundance Analysis

Species were ranked according to relative observation frequency to evaluate community dominance and evenness.

---

## Major Findings

- Forest recorded **108 unique species**, while Grassland recorded **107 unique species**.
- **88 species were shared** between the two habitats.
- The **Jaccard Similarity Index was approximately 69.29%**.
- Forest contained **20 habitat-specific observed species**, while Grassland contained **19**.
- Grassland showed slightly higher Shannon diversity, Simpson diversity, and Pielou's evenness.
- The Top 10 Forest species represented approximately **55.03%** of Forest observations.
- The Top 10 Grassland species represented approximately **51.20%** of Grassland observations.
- Both habitats recorded their highest species richness within approximately the **20–25°C temperature range**.
- Combined temperature-humidity analysis showed particularly high recorded richness around **20–25°C and 80–90% humidity**.
- Monitoring volume and species richness were not always directly proportional across administrative units.

> Observation frequency should not be interpreted directly as bird population abundance because monitoring effort and detectability can influence recorded counts.

---

## EDA Framework

The project explicitly includes all three major levels of exploratory analysis.

### Univariate Analysis

Analysis of individual variables such as temperature distributions and observation characteristics.

### Bivariate Analysis

Analysis of relationships between two variables, including temperature range and species richness.

### Multivariate Analysis

Combined analysis of multiple variables, including:

**Temperature × Humidity × Habitat × Species Richness**

---

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook
- Plotly
- Streamlit
- VS Code

---

## Project Structure

```text
Bird-Species-Observation-Analysis/
│
├── data/
│   ├── Bird_Monitoring_Data_FOREST.XLSX
│   └── Bird_Monitoring_Data_GRASSLAND.XLSX
│
├── notebook/
│   └── bird_analysis.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── eda.py
│   └── visualization.py
│
├── output/
│   ├── charts/
│   └── cleaned_data/
│
├── app.py
├── requirements.txt
└── README.md
```

---

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd Bird-Species-Observation-Analysis
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the Analysis

Open the Jupyter notebook:

```bash
jupyter notebook notebook/bird_analysis.ipynb
```

The notebook contains the complete analytical workflow, including data preparation, EDA, ecological metrics, visualizations, findings, limitations, and conclusions.

---

## Running the Dashboard

After the Streamlit application is configured:

```bash
streamlit run app.py
```

---

## Project Limitations

- The monitoring period covers only **May–July 2018**.
- Observation frequency may be affected by monitoring effort and species detectability.
- Environmental associations do not establish causal relationships.
- Sex classification completeness differs substantially between datasets.
- Habitat-specific observations do not prove species absence from another habitat.
- Detailed geographic mapping is limited by the available spatial information.

---

## Future Improvements

Future development could include:

- Multi-year bird monitoring data.
- Geographic coordinates and interactive biodiversity maps.
- Standardized survey-effort metrics.
- Conservation-status integration.
- Advanced statistical modelling.
- Species occurrence prediction.
- Long-term biodiversity trend analysis.

---

## Conclusion

The project demonstrates how structured data analysis can transform bird-monitoring records into meaningful ecological insights.

Although Forest and Grassland habitats show similar overall species richness, differences emerge in community evenness, dominant species, spatial patterns, environmental associations, and observation characteristics.

The project provides a reproducible analytical foundation for biodiversity monitoring and habitat-level decision support.
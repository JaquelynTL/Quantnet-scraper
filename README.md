# QuantNet Review Analytics: An NLP-Driven Approach to MFE Program Selection

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg) ![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-brightgreen.svg) ![NLTK](https://img.shields.io/badge/NLTK-NLP-yellow.svg) ![Status](https://img.shields.io/badge/Status-Active-success)

## Project Overview

This project leverages **Natural Language Processing (NLP)** techniques to automate the analysis of large volumes of university reviews from platforms like **QuantNet**. As a Master's student in Financial Engineering (MFE), navigating through unstructured feedback can be overwhelming. I developed this tool to extract quantitative insights from qualitative text.

The system automatically identifies key themes in reviews—such as **Career Development**, **Academic Curriculum**, and **Financial Cost**—and performs **Aspect-Based Sentiment Analysis (ABSA)** to assist candidates in making data-driven decisions.

## Key Features

* **Interactive ETL Pipeline**:
    * Integrates NLTK with a custom, domain-specific stopwords library.
    * Features an interactive interface allowing users to dynamically filter "noisy words" during runtime, with automatic persistence of cleaning logic.
* **Automatic Topic Modeling**:
    * Implements a dictionary-based mapping mechanism to categorize unstructured text into dimensions like `Career_Employment`, `Academics_Courses`, and `Student_Life`.
    * Supports JSON-based persistence for rule definitions, ensuring scalability and reusability.
* **Keyword Extraction**:
    * Calculates and visualizes Top-N high-frequency terms to quickly identify the focal points of reviews.
* **Aspect-Based Sentiment Analysis (ABSA)**:
    * (In Progress) Goes beyond document-level sentiment by scoring specific aspects (e.g., "Career Services" vs. "Curriculum") individually using sentence-level analysis.
* **Robust Backtesting Framework**:
    * Establishes a **"Human-in-the-loop"** validation process.
    * Facilitates the comparison between **VADER (Rule-based)** scores and **Human Annotation (Gold Standard)** to evaluate model accuracy before integrating advanced LLMs (e.g., GPT-4).

## Methodology

This project follows a rigorous data science workflow:

1.  **Text Preprocessing**:
    * Implementation of Tokenization, Lemmatization, and Stopwords Removal to clean raw text data.
2.  **Feature Engineering**:
    * Construction of a `Topic Map` to map tokens (e.g., `job`, `resume`, `internship`) to broader semantic categories (e.g., `Career`).
    * Optimization using **Dictionary Comprehension** and **Reverse Lookups** to achieve **O(1) time complexity** during topic assignment.
3.  **Sentiment Scoring**:
    * Utilization of **Sentence-level Tokenization** to isolate context.
    * Integration of the **VADER** model with keyword matching to calculate the Polarity Score for specific topics.
4.  **Evaluation (Backtesting)**:
    * Adoption of the academic standard **3-Class Scheme (-1, 0, 1)** for human annotation to establish a ground truth for model performance evaluation.

## Project Structure

```bash
.
├── qn02_anal_data.py        # [The Toolbox] Core utility library for ETL, NLP analysis, and scoring.
├── qn03_main.py             # [The Manager] Main execution script handling I/O and user interaction.
├── qn04_backtest.py         # [The Validator] Tool for generating human-backtesting datasets (Excel).
├── final_stop_words.csv     # Persisted domain-specific stopwords list.
├── final_topic_map.json     # JSON configuration for topic classification rules.
├── topic_summary.png        # Auto-generated visualization of topic distribution.
└── README.md                # Project documentation.
```

## Visualization Demo

The system automatically calculates the distribution of topics based on high-frequency vocabulary and generates a Horizontal Bar Chart, providing an intuitive view of what students discuss most.

![Topic Summary Chart](topic_summary.png)

## Tech Stack

* **Language**: Python 3.x
* **Data Manipulation**: Pandas, JSON
* **NLP Libraries**: NLTK (WordNet, VADER, Punkt)
* **Visualization**: Matplotlib
* **Development Env**: VS Code (Miniconda)

## Roadmap

* [x] **Phase 1**: Completed basic ETL pipeline and High-Frequency Word Analysis.
* [x] **Phase 2**: Implemented Interactive Topic Modeling and Dictionary-based Classification.
* [x] **Phase 3**: Established VADER Sentiment Scoring Baseline.
* [ ] **Phase 4 (Advanced)**: Integrate OpenAI GPT-4 API for **LLM-as-a-Judge** to automate annotation.
* [ ] **Phase 5 (Evaluation)**: Calculate Inter-Annotator Agreement (Cohen's Kappa) between Human, VADER, and LLM.

---
**Author**: Jaquelyn Chan (Master's Student in Financial Engineering)
**Contact**: [Your Email or LinkedIn Profile]
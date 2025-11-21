# **LDA Topic Modeling and WordCloud Generator**
## **Author: Yixin Ding**
 
## Overview
This tool performs Latent Dirichlet Allocation (LDA) topic modeling on text data and generates visualizations, including word clouds for each topic. It's designed to analyze news articles or any text corpus to discover underlying themes and topics.

## Features
- Text preprocessing (tokenization, lemmatization, stopword removal)
- Automatic topic number optimization using coherence scores
- LDA topic modeling with Gensim
- Topic visualization with word clouds
- Document-topic assignment
- Comprehensive output in CSV format

## Requirements
- Python 3.10.16
- Required packages:
- pandas==2.2.3
- numpy==1.23.5
- matplotlib==3.10.1
- seaborn==0.13.2
- wordcloud==1.9.4
- nltk==3.9.1
- gensim==4.3.3
- scikit-learn==1.6.1
- tqdm==4.67.1

## Installation

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install the required packages:
```bash
pip install pandas numpy matplotlib seaborn wordcloud nltk gensim tqdm
```

3. Download required NLTK resources:
```python
import nltk
nltk.download('stopwords')
nltk.download('wordnet')
```

## Usage

### Basic Usage

```python
from lda_wordcloud import main

# Run the pipeline with default settings
main(
    file_path='your_data.csv',
    text_columns=['headline', 'abstract', 'full_text'],
    output_dir='lda_results'
)
```

### Advanced Usage

```python
# Run with custom settings
main(
    file_path='your_data.csv',
    text_columns=['headline', 'abstract', 'full_text'],
    output_dir='lda_results',
    manual_best_topic=16,  # Specify number of topics directly
    generate_topic_wordclouds=True  # Generate individual wordclouds for each topic
)
```

### Command Line Usage

```bash
python lda_wordcloud.py --file_path your_data.csv --output_dir lda_results
```

## Input Format
The script expects a CSV file with text columns. The default configuration looks for columns named 'headline', 'abstract', and 'full_text'.

## Output
The script generates:
1. A coherence score plot to help select the optimal number of topics
2. Topic distribution visualization
3. Word clouds for all topics combined
4. Individual word clouds for each topic (optional)
5. A CSV file with the original data plus topic assignments

## Function Reference

### Core Functions

- `main(file_path, text_columns, output_dir, manual_best_topic, generate_topic_wordclouds)`: The main pipeline function.
- `preprocess_text(df, text_columns)`: Combines and cleans text columns.
- `tokenize_and_lemmatize(df)`: Tokenizes text and applies lemmatization.
- `find_optimal_topics(corpus, dictionary, texts, start, limit, step)`: Finds the optimal number of topics.
- `train_lda_model(corpus, dictionary, num_topics, passes)`: Trains the LDA model.
- `generate_wordcloud(lda_model, topic_id, title, top_n, output_dir)`: Generates word cloud visualizations.

## Tips for Large Datasets

For large datasets:
1. Increase memory allocation if needed
2. Set `generate_topic_wordclouds=False` to save time and resources
3. Consider reducing the number of passes in the LDA model training
4. Close matplotlib figures manually if using interactive mode

## Common Issues and Solutions

- **Long execution time**: Close matplotlib figures when they appear to allow the script to continue processing.
- **Memory errors**: Reduce the size of your dataset or increase your system's memory allocation.
- **Poor topic coherence**: Try different preprocessing steps or adjust the range of topics to test.

## Example Output

The script will generate:
- `coherence_values.png`: Plot showing coherence scores for different numbers of topics
- `topic_distribution.png`: Bar chart showing document distribution across topics
- `wordcloud_all_topics.png`: Combined word cloud for all topics
- `wordcloud_topic_1.png`, `wordcloud_topic_2.png`, etc.: Individual topic word clouds (if enabled)
- `news_with_topics.csv`: Original data with topic assignments added

## License
[MIT License](https://opensource.org/licenses/MIT)

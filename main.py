import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import LatentDirichletAllocation
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import matplotlib.pyplot as plt

# Download necessary NLTK data (only needs to be done once)
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Sample News Articles (Synthetic Data)
news_data = {
    'date': ['2023-01-01', '2023-01-01', '2023-01-02', '2023-01-02', '2023-01-03', '2023-01-03'],
    'article': [
        "New COVID variant spreads rapidly across Europe.",
        "Stock market experiences significant gains after tech rally.",
        "Political tensions rise as leaders clash over climate policy.",
        "Scientists discover new evidence of water on Mars.",
        "Inflation continues to climb, impacting consumer spending.",
        "Breakthrough in renewable energy technology announced."
    ]
}

df = pd.DataFrame(news_data)

# Preprocessing
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def preprocess_text(text):
    text = text.lower()
    text = ''.join([char for char in text if char.isalnum() or char.isspace()])
    words = text.split()
    words = [word for word in words if word not in stop_words]
    words = [lemmatizer.lemmatize(word) for word in words]
    return ' '.join(words)

df['processed_article'] = df['article'].apply(preprocess_text)

# Feature Extraction (TF-IDF)
tfidf_vectorizer = TfidfVectorizer(max_df=0.95, min_df=2, stop_words='english')
tfidf = tfidf_vectorizer.fit_transform(df['processed_article'])

# Topic Modeling (LDA)
num_topics = 3
lda = LatentDirichletAllocation(n_components=num_topics, random_state=42)
lda.fit(tfidf)

# Display Topics
def display_topics(model, feature_names, num_top_words=10):
    for topic_idx, topic in enumerate(model.components_):
        print(f"Topic {topic_idx}:")
        print(" ".join([feature_names[i]
                        for i in topic.argsort()[:-num_top_words - 1:-1]]))

print("Topics identified:")
display_topics(lda, tfidf_vectorizer.get_feature_names_out())

# Topic Distribution for each document
topic_results = lda.transform(tfidf)
df['topic'] = topic_results.argmax(axis=1)

print("\nTopic distribution per article:")
print(df[['article', 'topic']])

# Topic Trends Over Time (Simple Example)
topic_counts = df.groupby('date')['topic'].value_counts().unstack().fillna(0)

# Plotting Topic Trends
topic_counts.plot(kind='line', figsize=(10, 6))
plt.title('Topic Trends Over Time')
plt.xlabel('Date')
plt.ylabel('Number of Articles')
plt.legend(title='Topic')
plt.savefig('topic_trends.png') # Save the plot to a file
plt.show()
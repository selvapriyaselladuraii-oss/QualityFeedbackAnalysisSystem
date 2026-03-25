import pandas as pd
import sqlite3
import string
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

# Connect database
def load_feedback():
    conn = sqlite3.connect("feedback.db")
    df = pd.read_sql_query("SELECT feedback_text FROM feedback", conn)
    conn.close()
    return df

def clean_text(text):
    text = text.lower()
    text = "".join([char for char in text if char not in string.punctuation])
    words = text.split()
    words = [word for word in words if word not in stop_words]
    return " ".join(words)

def analyze_feedback():
    df = load_feedback()

    df["cleaned"] = df["feedback_text"].apply(clean_text)

    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(df["cleaned"])

    model = MultinomialNB()

    # Dummy training labels (since students didn't label sentiment)
    # We will auto-label using simple rule for demo
    df["sentiment"] = df["feedback_text"].apply(
        lambda x: "positive" if "good" in x.lower() else "negative"
    )

    y = df["sentiment"]
    model.fit(X, y)

    df["predicted_sentiment"] = model.predict(X)

    sentiment_counts = df["predicted_sentiment"].value_counts().to_dict()

    return sentiment_counts


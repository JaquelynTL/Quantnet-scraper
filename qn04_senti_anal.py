import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import matplotlib.pyplot as plt

#初始化
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    print("正在下載 NLTK 必要字典...")
    nltk.download('punkt')
    nltk.download('vader_lexicon')

sia = SentimentIntensityAnalyzer() #初始化
plt.style.use('ggplot')

#讀取資料
df_reviews = pd.read_csv('qn00ALL_SCHOOLS_reviews.csv')
df_reviews['body'] = df_reviews['body'].astype(str).fillna('')

map_df = pd.read_csv('final_topic_map.csv')
final_topic_map = dict(zip(map_df['Word'].str.lower(), map_df['Topic']))

#分析函數
def analyze_sentences_in_text(text, topic_map):
    results = []
    sentences = nltk.sent_tokenize(text) #將文章切成獨立的句子
    
    for sent in sentences:
        sent_lower = sent.lower()
        found_topics = set()
        
        for keyword, topic in topic_map.items():
            if keyword in sent_lower: 
                found_topics.add(topic)
        
        sentiment_score = sia.polarity_scores(sent)['compound'] #計算情緒分數 (這句話不管對應幾個主題，分數都是一樣的)
        
        if len(found_topics) > 0:
            for topic in found_topics: #同一個句子可能會記錄很多次，但這有助於後續算同一個評論的不同主題平均分數
                results.append({
                    'sentence': sent,
                    'topic': topic,      
                    'sentiment_score': sentiment_score
                })
        else: # 可以去分析那些 「在 Unclassified 裡面，但情緒分數極高或極低」 的句子。很有可能找到遺漏掉的大主題。
            results.append({
                'sentence': sent,
                'topic': 'Unclassified',
                'sentiment_score': sentiment_score
            })
        
    return results
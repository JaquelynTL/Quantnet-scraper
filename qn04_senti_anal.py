import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import matplotlib.pyplot as plt
import seaborn as sns

#初始化
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    print("正在下載 NLTK 必要字典...")
    nltk.download('punkt')
    nltk.download('punkt_tab')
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

all_sentences_data = [] #開始逐句分析情緒

for index, row in df_reviews.iterrows(): #iterrows():一列列讀取原始資料
    sentences_info = analyze_sentences_in_text(row['body'], final_topic_map)
    
    for item in sentences_info:
        item['school'] = row.get('school', 'Unknown')  #確保 school 資訊有被記下來：row.get('school', 'Unknown') 意思是用 row['school']，如果沒有這欄就填 'Unknown'
        all_sentences_data.append(item)

df_sentences = pd.DataFrame(all_sentences_data) 

if not df_sentences.empty:
    
    cols_order = ['school', 'topic', 'sentence', 'sentiment_score']
    df_output = df_sentences[cols_order] # 重新排列欄位
    df_output = df_output.sort_values(by=['school', 'topic']) # 依照學校和主題排序

    output_file = 'detailed_sentiment.csv'
    df_output.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"Detailed sentiment scores have been saved: {output_file}")
    print(df_output.head())

    df_summary = df_output.groupby(['school', 'topic'])['sentiment_score'].agg(['mean', 'count']).reset_index()
    df_summary.columns = ['school', 'topic', 'avg_score', 'comment_count']
    
    file_summary = 'avg_sentiment.csv'
    df_summary.to_csv(file_summary, index=False, encoding='utf-8-sig')
    print(f"Average sentiment scores have been saved: {file_summary}")

    pivot_value = df_summary.pivot(index='school', columns='topic', values='avg_score')
    pivot_annot = df_summary.pivot(index='school', columns='topic', values='comment_count').fillna(0)

    plt.figure(figsize=(14, 8))
    
    sns.heatmap(pivot_value,       
                annot=pivot_annot, 
                fmt='.0f',         
                cmap='RdBu_r',     
                center=0,          
                vmin=-0.8, vmax=0.8, 
                linewidths=.5,     
                cbar_kws={'label': 'Average Sentimental Score'}) 

    plt.title('Sentiment Score Heatmap by School and Topic', fontsize=16)
    plt.ylabel('School', fontsize=12)
    plt.xlabel('Topic', fontsize=12)
    
    img_file = 'sentiment_heatmap.png'
    plt.tight_layout()
    plt.savefig(img_file, dpi=300)
    print(f"Heatmap has been saved: {img_file}")
    
    plt.show()

else:
    print("Error: No data has been generated.")



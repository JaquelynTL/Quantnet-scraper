#資料清理 #看是否可以合併，更精簡、更像資工系會寫的程式
import pandas as pd #為了讀取檔案
import re #移除標點符號和數字
import os
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer #匯入詞形還原器
from collections import Counter

LEMMATIZER = WordNetLemmatizer() #建立物件（機器開機，執行 WordNetLemmatizer()裡的 __init__，也就是把 WordNet 字典資料庫載入到電腦的記憶體裡，也就是 LEMMATIZER 現在記住了整本字典）

def get_nltk_stopwords():
    try: #檢查本地端是否有這個檔案
        nltk.data.find('corpora/stopwords')
        nltk.data.find('corpora/wordnet') #檢查還原器(WordNet)的資料包
        nltk.data.find('corpora/omw-1.4')
    except LookupError: #只有在找不到的時候才執行下載
        nltk.download('stopwords')
        nltk.download('wordnet') 
        nltk.download('omw-1.4')
    
    return set(stopwords.words('english')) #用 set 可以用hash方法，程式自動計算該字的編號，然後對編號就好了

def preprocess_text(text_to_clean, stop_words_set):

    if pd.isna(text_to_clean) or not isinstance(text_to_clean, str): # 檢查是否為有效字串(只要用""弄起來的就是，這裡只是在看類型，並不能確定有沒有數字），如果不是 (例如是空值 NaN 或數字)，返回一個空列表 # pd.isna 檢查是否是空字串。isinstance() 前面輸入要檢查的東西，後面是要檢查的類別，可以是 str,int,list 等等，最後輸出布林值。
        return []

    text = re.sub(r'[^a-zA-Z\s]', '', text_to_clean.lower()) # 標準化字串 re.sub(pattern, replacement, string):在 string 裡，找到所有符合 pattern 的，用 replacement 取代（轉小寫，並移除所有「非」英文字母）\s:代表任何空白字元
    tokens = text.split() # 斷詞 (Tokenize)：依據空白，切割成單字列表
    lemandfil_tokens = [LEMMATIZER.lemmatize(word) for word in tokens]
    filtered_tokens = [ #移除停用詞：[ (要放進去的東西) (for 迴圈) (if 判斷式) ]
        word for word in lemandfil_tokens # word 是變數，可以隨便設
        if word not in stop_words_set and len(word) > 2 #因為停用詞裡有很多2個字以下的字詞已經被刪掉，因此做了一個取捨，也先丟掉縮寫的專有名詞，但這個在其他的文章要清洗資料的時候要注意！
    ]

    return filtered_tokens

def load_and_clean_data(file_path, column_to_clean, custom_domain_stopwords=set()): #custom_domain_stopwords (set): 【新】你從主程式傳入的「領域停用詞」
    print(f"Start Loading and Cleaning '{file_path}'")

    if not os.path.exists(file_path): #檢查檔案是否存在
        print(f"Can't find the file: '{file_path}'")
        return None  

    try:
        df = pd.read_csv(file_path) #檢查檔案是否可以讀取
    except Exception as e:
        print(f"Error when reading: {e}")
        return None  

    if column_to_clean not in df.columns: #檢查指定的清理欄位是否存在
        print(f"Can't find designate '{column_to_clean}' column in '{file_path}'")
        return None 
    
    nltk_stopwords = get_nltk_stopwords() 
    final_stop_words = nltk_stopwords.union(custom_domain_stopwords) #合併你傳入的「客製化」停用詞 

    df['processed_tokens'] = df[column_to_clean].apply(
        lambda text: preprocess_text(text, final_stop_words) 
    )# lambda:匿名函數，text:迴圈每次拿出來的那筆評論把它暫時稱作 text，然後再丟入前面的 def 進行清理

    return df #df包含了新的欄位processed_tokens 的檔案

def get_all_word_counts(tokens_series):
    try:
        all_words = [word for list_of_words in tokens_series for word in list_of_words]
    except Exception as e:
        print(f"Error flattening tokens_series:{e}")
        return Counter()
    return Counter(all_words)

def get_word_frequency(tokens_series, top_n):    
    word_counts = get_all_word_counts(tokens_series) #計算每個字出現的次數
    return word_counts.most_common(top_n) #回傳排序後，前 n 名的結果

def calculate_topic_counts(word_counts_counter, topic_map_dict): #裡面的元素是 每個字字頻表、主題分類表
    #建一個反向查找表（提高效能）
    word_to_topic_lookup = {}
    for topic, words_list in topic_map_dict.items():
        for i in words_list:
            word_to_topic_lookup[i] = topic
    
    topic_summary_counts = {topic:0 for topic in topic_map_dict.keys()} #建一個字典存每個主題的總數，並預設為0
    
    for word,count in word_counts_counter.items():
        topic = word_to_topic_lookup.get(word) #去反向查找表找現在在看的詞頻列表裡的那個字
        if topic:
            topic_summary_counts[topic] += count
    return topic_summary_counts


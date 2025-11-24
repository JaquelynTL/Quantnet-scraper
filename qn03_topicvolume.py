import pandas as pd
import os 
import qn02_anal_data
import json 
import matplotlib.pyplot as plt

def main():
    input_file = input("Type in your CSV file name: ")
    if not input_file:
        print("There isn't any file.")
        return
    
    column_to_clean = input("Type in the column you want to clean: ")
    if not column_to_clean:
        print("You didn't type in the column.")
        return
    
    stop_words_file = 'final_stop_words.csv'
    top_words_file = 'final_top_words.csv'
    if os.path.exists(stop_words_file):
        try:
            df_stopwords = pd.read_csv(stop_words_file)
            if 'stopword' in df_stopwords.columns:
                MY_DOMAIN_STOPWORDS = set(df_stopwords['stopword'].tolist())
            else:
                MY_DOMAIN_STOPWORDS = set() #建一個空的集合
        except Exception as e: #讀取
            print(f"讀取 {stop_words_file} 失敗")
            MY_DOMAIN_STOPWORDS = set()
    else:
        MY_DOMAIN_STOPWORDS = set()

    top_words = []

    while True:
        print(f"Start a new MY_DOMAIN_STOPWORDS.")

        df_cleaned = qn02_anal_data.load_and_clean_data( #清數據
            file_path=input_file, 
            column_to_clean=column_to_clean, 
            custom_domain_stopwords=MY_DOMAIN_STOPWORDS
        )

        if df_cleaned is None:
            break

        top_words = qn02_anal_data.get_word_frequency(
            tokens_series=df_cleaned['processed_tokens'], 
            top_n=48
        )
        print(top_words)

        new_words = input("Please pick the noisy words in the list, and type it in with , between.\n (If there isn't any words you want to type, press ENTER.)")
        if not new_words:
            break

        new_words_list = new_words.split(',') #用逗號切開，變成一個列表
        new_words_cleaned = [word.strip().lower() for word in new_words_list if word.strip()] #if word.strip() 是要判斷是否為空字串，若是空白則會是 False 不會繼續下一個動作。
        MY_DOMAIN_STOPWORDS.update(new_words_cleaned)

    df_stopwords = pd.DataFrame(sorted(list(MY_DOMAIN_STOPWORDS)), columns=['stopword'])
    df_stopwords.to_csv(stop_words_file, index=False, encoding='utf-8-sig')
    df_top_words = pd.DataFrame(top_words, columns=['word', 'count'])
    df_top_words.to_csv(top_words_file, index=False, encoding='utf-8-sig')

    if top_words:
        print(f"High frequency word list is created: {','.join(df_top_words['word'].tolist())}")
    else:
        print("\nNo top words generated.")

    #分類字詞
    topic_map = {}
    output_json_file = 'final_topic_map.json'
    if os.path.exists(output_json_file):
        print(f"Your topic words' dictionary had exists.")
        try:
            with open(output_json_file,'r', encoding = 'utf-8') as f:
                topic_map = json.load(f) #把檔案內容讀進 topic_map
        except Exception as e:
            print(f"Fail on loading '{output_json_file}'：{e}")

    else:
        num_topics = 0
        try:
            num_topics_str = input("\nPlease type in the number of topics:(in integer term)")
            num_topics = int(num_topics_str)
            if num_topics <= 0:
                num_topics = 0
        except ValueError:
            print(f"Invalid input. Skipping topic creation.")
            num_topics = 0

        if num_topics > 0:
            for i in range(num_topics):
                topic_name = input("Please type in the topic name (e.g., work):")
                if not topic_name:
                    print("Topic name cannot be empty. Skipping this topic.")
                    continue
                
                topic_words = input(f"Please type the words for '{topic_name}'(seperated by comma):")
                
                words_list  = [word.strip().lower() for word in topic_words.split(',') if word.strip()] #先把 topic_words 裡的所有東西用逗號切開，然後再將空白字元刪掉，再清除字的前後的空白和變成小寫
                if words_list:
                    topic_map[topic_name] = words_list #將前面清好的字全部傳進前面設定的 topic_name 裡
                else:
                    print(f"No words provided for '{topic_name}'.")
            
            if topic_map:
                try:
                    with open(output_json_file,'w',encoding = 'utf-8') as f:
                        json.dump(topic_map, f,indent = 2, ensure_ascii = False)
                        print(f"\nSuccessfully created and saved '{output_json_file}'")
                except Exception as e:
                    print(f"儲存 '{output_json_file}' 失敗: {e}")
            else:
                print("\nNo topics were created. File not saved.")

    #算總詞頻，畫圖表示
    output_image_file = 'topic_summary.png'
    if top_words and topic_map:
        topic_totals = qn02_anal_data.calculate_topic_counts(
            word_counts_counter = dict(top_words), 
            topic_map_dict = topic_map
        )
        if topic_totals:
            s = pd.Series(topic_totals).sort_values(ascending=True)
            #plt.figure(figsize = (12,8))
            
            ax = s.plot( #畫圖
                kind = 'barh',
                figsize = (12,8),
                color = 'darkseagreen',
                edgecolor = 'darkgreen',
                width = 0.7,
            )

            threshold = 500 
            values = s.values  # 取得數據數值
            container = ax.containers[0] # 取得長條圖物件

            # 第一組：數值「大於」門檻 -> 放裡面 (Padding 用負數，靠右內縮)
            # 我們自製一個標籤列表：符合條件的給數字，不符合的給空字串 ''
            labels_inside = [f'{v}' if v > threshold else '' for v in values]
            ax.bar_label(container, labels=labels_inside, label_type='edge', padding=-50, fontsize=18, fontweight = 'medium')
            
            # 第二組：數值「小於等於」門檻 -> 放外面 (Padding 用正數，往右延伸
            labels_outside = [f'{v}' if v <= threshold else '' for v in values]
            ax.bar_label(container, labels=labels_outside, label_type='edge', padding=5, fontsize=18, fontweight = 'medium')
            
            labels = [item.get_text() for item in ax.get_yticklabels()] #取的 y軸目前的標籤
            wrapped_labels = [label.replace('/','/\n') for label in labels] #設定每行最多十個字元就換行
            ax.set_yticklabels(wrapped_labels, fontsize = 20) #把換行後的標籤設回去，並放大字體

            ax.set_title('Topic Mentions (from Top 48 Words)', fontsize = 24, fontweight = 'bold')
            ax.set_xlabel('Total Mentions', fontsize = 16) #X軸
            ax.set_ylabel('Topic', fontsize = 16)#Y軸
            ax.tick_params(axis = 'x', labelsize = 14) #設定 x 軸刻度字體大小
            ax.grid(axis = 'x', linestyle = '--', alpha = 0.5) #加格線

            plt.tight_layout() # 確保主題名稱不會被裁切
            plt.savefig(output_image_file)
            plt.close() #關閉畫布
            print(f"Fig has been saved in '{output_image_file}'")
        else:
            print("topic_totals is empty, can't draw the fig.")
    else:
        print("top_words or topic_map is empty, can't calculate.")


#修圖表的呈現

if __name__ == "__main__":
    main()


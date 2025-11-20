#%%
#下載文字資料
import time
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import json
import os
import csv
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def scrape_all_reviews_for_school(driver, base_url, school_name):
    """
    爬取指定學校的「所有」評論頁面。
    - 包含「重複內容偵測」邏輯來防止無限迴圈。
    """
    
    all_reviews_data = []
    page_number = 1
    seen_review_ids = set()
    
    while True:
        if page_number == 1:
            url = base_url
        else:
            url = f"{base_url}?page={page_number}"

        print(f"--- 正在載入 Page {page_number} ---")
        print(f"URL: {url}")
        
        driver.get(url)
        
        MAIN_CONTAINER_SELECTOR = "div.message.message--simple"
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, MAIN_CONTAINER_SELECTOR))
            )
        except TimeoutException:
            print(f"在 Page {page_number} 找不到評論。假設這是最後一頁。")
            break

        html_content = driver.page_source
        soup = BeautifulSoup(html_content, 'html.parser')
        review_blocks = soup.select(MAIN_CONTAINER_SELECTOR)

        if not review_blocks:
            print(f"在 Page {page_number} 抓不到 review_blocks。停止。")
            break

        first_review_on_page = review_blocks[0]
        anchor_tag = first_review_on_page.select_one(".u-anchorTarget")
        
        if anchor_tag and 'id' in anchor_tag.attrs:
            review_id = anchor_tag['id']
            if review_id in seen_review_ids:
                print(f"在 Page {page_number} 偵測到重複內容 ({review_id})。完成此學校的爬取。")
                break
            seen_review_ids.add(review_id)
        else:
            print(f"警告：在 Page {page_number} 找不到評論錨點 ID。無法偵測重複頁面。")

        print(f"在 Page {page_number} 找到 {len(review_blocks)} 篇新評論。正在解析...")

        for review in review_blocks:
            user_tag = review.select_one(".message-attribution-user .username")
            user = user_tag.text.strip() if user_tag else "Anonymous"
            rating_tag = review.select_one(".message-attribution .ratingStars")
            rating = "N/A"
            if rating_tag and 'title' in rating_tag.attrs:
                rating = rating_tag['title'].split(" ")[0]
            headline_tag = review.select_one('dl[data-field="reviewHeadline"] dd strong')
            headline = headline_tag.text.strip() if headline_tag else "No Headline"
            body_tag = review.select_one("div.message-body")
            body = "No Body"
            if body_tag:
                for br in body_tag.find_all("br"):
                    br.replace_with("\n")
                body = body_tag.text.strip()
            sub_ratings = {}
            sub_rating_blocks = review.select(".message-fields--after dl.pairs--customField")
            for block in sub_rating_blocks:
                label_tag = block.select_one("dt")
                value_tag = block.select_one("dd span.ratingStars")
                if label_tag and value_tag and 'title' in value_tag.attrs:
                    label = label_tag.text.strip()
                    value = value_tag['title'].split(" ")[0]
                    sub_ratings[label] = value
            
            review_data = {
                "school": school_name,
                "user": user,
                "rating": rating,
                "headline": headline,
                "body": body,
                "sub_ratings": sub_ratings
            }
            all_reviews_data.append(review_data)
        
        page_number += 1
        time.sleep(1)
        
    return all_reviews_data


def save_to_csv(reviews_data, filename="quantnet_reviews.csv"):
    """
    儲存 CSV 函數 (保持不變)
    """
    if not reviews_data:
        print("沒有爬取到任何資料，不建立 CSV 檔案。")
        return

    base_headers = ['school', 'user', 'rating', 'headline', 'body']
    sub_rating_keys = set()
    for review in reviews_data:
        sub_rating_keys.update(review.get('sub_ratings', {}).keys())
    
    sorted_sub_headers = sorted(list(sub_rating_keys))
    all_headers = base_headers + sorted_sub_headers

    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=all_headers)
            writer.writeheader()
            
            for review in reviews_data:
                flat_row = {
                    'school': review.get('school'),
                    'user': review.get('user'),
                    'rating': review.get('rating'),
                    'headline': review.get('headline'),
                    'body': review.get('body'),
                }
                for sub_key in sorted_sub_headers:
                    flat_row[sub_key] = review.get('sub_ratings', {}).get(sub_key, 'N/A')
                
                writer.writerow(flat_row)
        
        print(f"\n已將 {len(reviews_data)} 篇(來自所有學校)的爬蟲結果寫入 {filename}")

    except Exception as e:
        print(f"儲存 CSV 檔案時發生錯誤: {e}")


def main():
    """
    主函數 (已更新為您提供的新清單)
    """
    
    # --- 關鍵修改：使用您提供的 24 間學校清單 ---
    SCHOOLS_TO_SCRAPE = {
        "princeton": "https://quantnet.com/resources/princeton-university-master-in-finance.6/reviews",
        "baruch": "https://quantnet.com/resources/baruch-college-master-in-financial-engineering.1/reviews",
        "carnegie_mellon": "https://quantnet.com/resources/carnegie-mellon-university-ms-in-computational-finance.7/reviews",
        "ucb": "https://quantnet.com/resources/university-of-california-berkeley-master-of-financial-engineering.3/reviews",
        "mit": "https://quantnet.com/resources/massachusetts-institute-of-technology-master-of-finance.9/reviews",
        "columbia_mfe": "https://quantnet.com/resources/columbia-university-masters-in-financial-engineering.5/reviews",
        "uo_chicago": "https://quantnet.com/resources/university-of-chicago-ms-in-financial-mathematics.11/reviews",
        "giot": "https://quantnet.com/resources/georgia-institute-of-technology-ms-in-quantitative-and-computational-finance.15/reviews",
        "columbia_mafn": "https://quantnet.com/resources/columbia-university-ma-in-mathematics-of-finance-mafn.12/reviews",
        "cornell": "https://quantnet.com/resources/cornell-university-master-in-financial-engineering.8/reviews",
        "nyu_tsoe": "https://quantnet.com/resources/nyu-tandon-school-of-engineering-ms-in-financial-engineering.17/reviews",
        "ncst": "https://quantnet.com/resources/north-carolina-state-university-master-in-financial-mathematics.35/reviews",
        "new_york": "https://quantnet.com/resources/new-york-university-ms-in-mathematics-in-finance.2/reviews",
        "rutgers": "https://quantnet.com/resources/rutgers-university-master-of-quantitative-finance.14/reviews",
        "fordham": "https://quantnet.com/resources/fordham-university-ms-in-quantitative-finance.22/reviews",
        "uw": "https://quantnet.com/resources/university-of-washington-ms-computational-finance-risk-management.19/reviews",
        "ucla": "https://quantnet.com/resources/university-of-california-los-angeles-master-of-financial-engineering.10/reviews",
        "siot": "https://quantnet.com/resources/stevens-institute-of-technology-master-in-financial-engineering.20/reviews",
        "uiuc": "https://quantnet.com/resources/university-of-illinois-urbana-champaign-master-of-financial-engineering.24/reviews",
        "uo_minnesota": "https://quantnet.com/resources/university-of-minnesota-master-of-financial-mathematics.21/reviews",
        "bu": "https://quantnet.com/resources/boston-university-ms-in-mathematical-finance-and-financial-technology.16/reviews",
        "ucsd": "https://quantnet.com/resources/university-of-california-san-diego-master-of-quantitative-finance.85/reviews",
        "uo_ncac": "https://quantnet.com/resources/university-of-north-carolina-at-charlotte-ms-in-mathematical-finance.50/reviews",
        "johns_hopkins": "https://quantnet.com/resources/johns-hopkins-university-financial-mathematics-mse.34/reviews",
    }
    # --- 清單更新完畢 ---

    print(f"總共準備爬取 {len(SCHOOLS_TO_SCRAPE)} 間學校的評論...")

    script_dir = os.path.dirname(os.path.realpath(__file__))
    driver_path = os.path.join(script_dir, "chromedriver")
    
    if not os.path.exists(driver_path):
        print(f"致命錯誤：在 {driver_path} 找不到 chromedriver！")
        return
        
    print(f"正在使用 WebDriver: {driver_path}")
    
    all_schools_all_reviews = []

    for school_name, base_url in SCHOOLS_TO_SCRAPE.items():
        print("\n" + "="*50)
        print(f"開始處理: {school_name.upper()}")
        print(f"Base URL: {base_url}")
        print("="*50)
        
        # 修正 ChromeOptions 重複使用
        options = uc.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-sh-usage")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

        driver = None
        try:
            driver = uc.Chrome(
                driver_executable_path=driver_path, 
                options=options, 
                version_main=141 # 您的版本
            )
            
            reviews = scrape_all_reviews_for_school(driver, base_url, school_name) 

            if reviews:
                print(f"成功爬取到 {len(reviews)} 篇 {school_name} 的評論。")
                all_schools_all_reviews.extend(reviews)
            else:
                print(f"爬取 {school_name} 失敗，或該學校沒有評論。")
        
        except Exception as e:
            print(f"處理 {school_name} 時發生未預期的錯誤: {e}")
        
        finally:
            if driver:
                driver.quit()
                print("瀏覽器已關閉。")
        
        print("\n休息 3 秒鐘...")
        time.sleep(3) 

    print("\n" + "="*50)
    print("所有爬取任務已全部完成！")
    
    if all_schools_all_reviews:
        save_to_csv(all_schools_all_reviews, "ALL_SCHOOLS_reviews.csv")
    else:
        print("所有學校均未爬取到任何評論。")

if __name__ == "__main__":
    main()

#%%
#紀錄客製化停用詞
#program, finance, like, also, get , time, one, financial , experience, good, service, great, lot, year, many, help, would, quant, opportunity, school, make, mfe, really, programming, well, much, math, people, offer, background, quantitative, even, management, take, learning, faculty, dont, skill,think, best, engineering, risk, teaching, taught, semester, learn, tell, application, want, trading, new, need, helpful, know, process, better, first, knowledge, director, review, material, strong, quality, thing, different, stochastic, working,  every, give, find, department, etc, option,top, used, overall, market, elective, choose, mathematics, got, professional, could, way, graduate, practical, current, fulltime, hard, looking, theory, university, still, come, useful, calculus, group, derivative, placement, degree, world, always, extremely, excellent,field, feel, mscf, office, doe, however, pricing, statistic, others, topic, python, data, support, bit, applied, two, part, question, able, highly, enough, made, focus, use, method, practitioner, problem,important, study, master, teach, resource, since, real, say, graduated, definitely, recommend, believe, rigorous, area, right, role, chicago, start, portfolio, found, science, quite, campus, interest, summer,asset, team, position, big, bank, event, though, full, high, quarter, see, machine, development, especially, understand, provide, provide, apply, everyone, level, model, analysis,technical,future,going,term,admitted,nyu,credit,fixed,pretty,month,matlab,learned,side,reputation,concept,offered,required,life,core,provides,back,international,almost,selection,columbia,set,given,point,everything,sure,amazing,may,flexibility,youre,income,fall,effort,advanced,refresher,choice,helped,around,day,stevens,mit,getting,investment,another,without,end,cfrm,mathematical,number,foundation,undergrad,solid,although,available,online,practice,understanding,fund,computational,comment,language,didnt,economics,care,unique,exam,applicable,uchicago,name,based,graduation,note,large,goal,cdo,second,came,little,decision,coding,including,already,long,status,something,making,mba,major,computer,ive,cohort,small,provided,taking,several,interested,took,component,suggestion,prepared,theoretical,dedicated,city,advice,put,cover,challenging,general,hedge,week,build,far,difficult,bad,friend,willing,subject,cmu,york,special,value,easy,place,nice,worked,coming,book,three,using,example,final,education,might,never,basic,mfm,chose,information,various,anyone,done,related,aspect,search,relevant,try,environment,personally,individual,path,numerical,strategy,computing,december,prepare,outside,size,youll,incoming,truly,interesting,personal,session,chance,baruch,seminar,undergraduate,grade,insight,competitive,change,access,actually,intense,currently,studied,finmath,improve,prior,felt,probability,series,share,last,case,less,probably,mostly,valuable,fair,reason,within,hour,cost,interaction,directly,diverse,ucla,statistical,preparation,talk,helping,social,admission,addition,multiple,throughout,thats,keep,success,due,meet,modeling,least,realworld,feedback,person,yes,succeed,doesnt,advantage,allows,someone,strength,classroom,trader,instead,rate,nyc,challenge,country,exposure,positive,thought,needed,structure,usually,main,lack,amount,mark,wanted,msfm,across,enjoyed,street,expect,particularly,smart,gain,anything,possible,email,kind,state,look,sloan,opinion,berkeley,joining,supportive,system,analyst,guidance,designed,roger,content,specific,standard,ask,allowed,either,offering,technique,building,said,often,attend,community,body,happy,nothing,worth,simply,brand,website,huge,plus,outstanding,recent,applying,quantnet,fact,together,optimization,add,expectation,rather,structured,finding,tool,analytics,msfe,covered,range,connect,list,land,answer,beyond,limited,whole,flexible,early,started,sometimes,college,track,center,compared,half,handson,true,hope,focused,free,speak,among,star,liked,besides,whether,issue,parttime,emphasis,necessary,must,anderson,corporate,training,vba,received,later,clear,fun,emily,mock,close,successful,heavy,stats,tough,spend,previous,ever,studying,experienced,cant,let,chinese,cornell,idea,ethnic,matter,short,gave,trying,sense,relatively,love,majority,mainly,stay,join,mean,september,prep,genuinely,decent,joined,taken,stand,result,hand,stuff,ability,seems,expected,cannot,seem,deep,mafn,starting,relationship,plenty,wish,knowledgeable,gpa,upon,china,become,super,mind,left,depending,excel,couple,along,java,next,lee,wide,fantastic,leading,perhaps,monte,carlo,banking,benefit,schedule,regression,complex,recently,hunting,pro,potential,particular,certain,econometrics,info,member,mentioned,absolutely,heard,seen,technology,perspective,favorite,talking,candidate,depth,expert,wasnt,mention,graduating,stat,allow,cheating,towards,seb,meredith,mfin,bring,attention,con,presentation,equity,requirement,theyre,giving,entire,fundamental,ready,involved,simulation,communication,comprehensive,approach,batch,deal,exceptional,touch,guy,fit,software,attended,reading,code,security,discussion,develop,difference,providing,complete, accounting
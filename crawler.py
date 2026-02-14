import tkinter as tk
from tkinter import scrolledtext, messagebox
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import time
import pandas as pd
import threading  # GUI 프리징 방지 - 백그라운드 스레드

ua = UserAgent()

def crawl_ids(keyword, text_box):
    ids = []
    max_pages = 10  # 안전 제한 - 무한 루프 방지
    page = 1
    found_empty = False

    # Selenium 설정: headless (은밀하게)
    options = Options()
    options.headless = True
    options.add_argument(f'user-agent={ua.random}')  # UA 위장
    # Proxy 추가 옵션 (필요 시: options.add_argument('--proxy-server=http://your-proxy-ip:port'))
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    while page <= max_pages and not found_empty:
        url = f"https://section.blog.naver.com/Search/NickAndId.naver?pageNo={page}&keyword={keyword}"
        text_box.insert(tk.END, f"페이지 {page} 크롤링 중...\n")
        text_box.see(tk.END)  # 스크롤 다운

        try:
            driver.get(url)
            time.sleep(3)  # JS 로드 대기
            soup = BeautifulSoup(driver.page_source, 'html.parser')

            # 결과 목록: div class='list_search_name'
            results = soup.find_all('div', class_='list_search_name')

            if not results:
                found_empty = True  # 빈 페이지 - 중단
                text_box.insert(tk.END, f"페이지 {page} 빈 결과 - 크롤링 종료\n")
                break

            for result in results:
                id_tag = result.find('div', class_='domain')
                if id_tag:
                    blog_id = id_tag.text.strip()
                    if blog_id and blog_id not in ids:
                        ids.append(blog_id)
                        text_box.insert(tk.END, f"  → 아이디: {blog_id}\n")
                        text_box.see(tk.END)

            time.sleep(5)  # 블록 방지

        except Exception as e:
            text_box.insert(tk.END, f"페이지 {page} 오류: {e} - 다음 시도\n")
            time.sleep(10)  # 에러 시 대기 늘림

        page += 1

    driver.quit()

    # 결과 저장
    if ids:
        df = pd.DataFrame({'blog_id': ids})
        df.to_csv('naver_blog_ids.csv', index=False, encoding='utf-8-sig')
        text_box.insert(tk.END, f"\n총 {len(ids)}개 아이디 수집 완료 → naver_blog_ids.csv 저장됨\n")
    else:
        text_box.insert(tk.END, "아이디 없음 - 구조 바뀌었나?\n")

def start_crawling():
    keyword = entry.get().strip()
    if not keyword:
        messagebox.showerror("오류", "키워드 입력해라, 브루스!")
        return

    # 백그라운드 스레드 - GUI 프리징 방지
    threading.Thread(target=crawl_ids, args=(keyword, text_box)).start()

# GUI 창
root = tk.Tk()
root.title("Hades' Naver ID Crawler - 해킹 스타일")
root.geometry("600x400")

tk.Label(root, text="키워드 입력 (e.g., 코인):").pack(pady=10)
entry = tk.Entry(root, width=50)
entry.pack()

button = tk.Button(root, text="크롤링 시작", command=start_crawling)
button.pack(pady=10)

text_box = scrolledtext.ScrolledText(root, width=70, height=20)
text_box.pack(pady=10)

root.mainloop()
import os
import re
import requests
import csv
from lxml import html


# 常量
MOVIE_LIST_FILE = "csv_data/movie_list2.csv"
TMDB_BASE_URL = "https://www.themoviedb.org"
TMDB_TOP_URL_1 = "https://www.themoviedb.org/movie/top-rated"
TMDB_TOP_URL_2 = "https://www.themoviedb.org/discover/movie/items"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

LANG = "zh-CN"


# 保存电影数据, 保存为 csv 文件
def save_all_movies(all_movies):
    os.makedirs(os.path.dirname(MOVIE_LIST_FILE), exist_ok=True)
    with open(MOVIE_LIST_FILE, "w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["电影名", "年份", "上映时间", "类型", "时长", "评分", "语言", "导演", "作者", "宣传语", "简介"])
        writer.writeheader()
        writer.writerows(all_movies)


# 获取电影年份
def get_movie_year(movie_years):
    movie_year = movie_years[0].strip() if movie_years else ""
    return movie_year.replace("(", "").replace(")", "")


# 获取电影上映时间
def get_movie_publish_date(movie_dates):
    movie_date = movie_dates[0].strip() if movie_dates else ""
    # 中文页面格式: 1994-09-23 (US)
    match = re.search(r"\d{4}-\d{2}-\d{2}", movie_date)
    if match:
        return match.group()
    # 英文页面兼容: 09/23/1994 (US)
    match = re.search(r"(\d{2})/(\d{2})/(\d{4})", movie_date)
    if match:
        return f"{match.group(3)}-{match.group(1)}-{match.group(2)}"
    return ""


# 获取电影时长 (统一转换为分钟)
def get_movie_cost_time(movie_cost_times):
    movie_cost_time = movie_cost_times[0].strip() if movie_cost_times else ""
    h_res = re.search(r"(\d+)h", movie_cost_time)
    m_res = re.search(r"(\d+)m", movie_cost_time)
    h = int(h_res.group(1)) if h_res else 0
    m = int(m_res.group(1)) if m_res else 0
    return h * 60 + m


# 获取电影详情
def get_movie_info(movie_info_url):
    movie_response = requests.get(movie_info_url, headers=HEADERS, timeout=60)
    print(f"发送请求 {movie_info_url}, 获取电影详情数据 ...")

    movie_doc = html.fromstring(movie_response.text)

    # 电影名
    movie_names = movie_doc.xpath("//section[contains(@class,'header poster')]//h2/a/text()")

    # 年份
    movie_years = movie_doc.xpath("//span[@class='tag release_date']/text()")

    # 上映时间
    movie_dates = movie_doc.xpath("//span[@class='release']/text()")

    # 类型
    movie_tags = movie_doc.xpath("//span[@class='genres']/a/text()")

    # 时长
    movie_cost_times = movie_doc.xpath("//span[@class='runtime']/text()")

    # 评分
    movie_scores = movie_doc.xpath("//div[@class='user_score_chart']/@data-percent")

    # 语言: facts 区域第3个 p (p[1]=原始标题, p[2]=状态, p[3]=原始语言)
    movie_lang_el = movie_doc.xpath("//section[contains(@class,'facts')]//p[3]/text()")
    movie_language = movie_lang_el[-1].strip() if movie_lang_el else ""

    # 导演
    movie_directors = movie_doc.xpath(
        "//ol[contains(@class,'people no_image')]/li[contains(.//p[@class='character'],'Director')]//a/text()"
    )

    # 作者 (导演之外的创作人员如 Screenplay, Novel, Writer 等)
    movie_authors = movie_doc.xpath(
        "//ol[contains(@class,'people no_image')]/li[not(contains(.//p[@class='character'],'Director'))]//a/text()"
    )

    # 宣传语
    movie_slogans = movie_doc.xpath("//h3[@class='tagline']/text()")

    # 简介
    movie_descriptions = movie_doc.xpath("//div[@class='overview']/p/text()")

    movie_info = {
        "电影名": movie_names[0].strip() if movie_names else "",
        "年份": get_movie_year(movie_years),
        "上映时间": get_movie_publish_date(movie_dates),
        "类型": ", ".join(movie_tags) if movie_tags else "",
        "时长": get_movie_cost_time(movie_cost_times),
        "评分": movie_scores[0].strip() if movie_scores else "",
        "语言": movie_language,
        "导演": ", ".join(movie_directors) if movie_directors else "",
        "作者": ", ".join(movie_authors) if movie_authors else "",
        "宣传语": movie_slogans[0].strip() if movie_slogans else "",
        "简介": movie_descriptions[0].strip() if movie_descriptions else "",
    }
    return movie_info


# 主函数
def main():
    all_movies = []

    for page_num in range(1, 6):
        # 1. 发送请求获取高分电影榜单
        if page_num == 1:
            response = requests.get(f"{TMDB_TOP_URL_1}?language={LANG}", headers=HEADERS, timeout=60)
        else:
            form_data = (
                f"page={page_num}"
                f"&include_adult=false"
                f"&language={LANG}"
                f"&sort_by=vote_average.desc"
                f"&vote_average.gte=0"
                f"&vote_average.lte=10"
                f"&vote_count.gte=300"
            )
            response = requests.post(TMDB_TOP_URL_2, data=form_data, headers=HEADERS, timeout=60)
        print(f"发送请求, 访问第{page_num}页的数据, 获取TMDB电影榜单数据 ...")

        # 2. 解析电影卡片列表
        document = html.fromstring(response.text)
        movie_list = document.xpath(f"//div[@id='page_{page_num}']//div[contains(@class,'poster-card')]")

        # 3. 遍历电影卡片获取详情
        for movie in movie_list:
            movie_urls = movie.xpath(".//a[contains(@href,'/movie/')]/@href")
            if movie_urls:
                href = movie_urls[0]
                movie_info_url = TMDB_BASE_URL + href.split("?")[0] + f"?language={LANG}"
                movie_info = get_movie_info(movie_info_url)
                all_movies.append(movie_info)

    # 4. 保存数据
    print("获取到所有的电影详情, 保存电影数据到CSV文件 ...")
    save_all_movies(all_movies)


if __name__ == "__main__":
    main()

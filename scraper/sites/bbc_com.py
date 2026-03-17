import requests
from bs4 import BeautifulSoup
from keywords.models import UserKeyword, ArticleKeywordMatch

keywords = UserKeyword.objects.all()
rss_link = "http://newsrss.bbc.co.uk/rss/newsonline_world_edition/americas/rss.xml"

def fetch_links_from_rss_bbc(rss_link):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(rss_link, headers=headers, timeout=10)
    response.raise_for_status()

    feed = feedparser.parse(response.content)
    return [entry.link for entry in feed.entries]


    links=[]

    for link in links:

        title,description,content,image_url = get_data_from_link_bbc(link)

        article = Article.objects.create(
            link = link,
            title=title,
            description=description,
            content = content,
            imge_url = image_url
        )

        for keyword in keywords:
            if keyword.keyword in article.text:
                articlekeywordmatch = ArticleKeywordMatch.objects.create(
                    article=article,
                    keyword=keyword,
                    user=keyword.user
                    
                )


def get_data_from_link_bbc(link):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    response = requests.get(link, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")
    
    title = soup.title.get_text(strip=True) if soup.title else ""
    
    description = ""
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc:
        description = meta_desc.get("content", "")
    
    image = ""
    og_image = soup.find("meta", property="og:image")
    if og_image:
        image = og_image.get("content", "")
    
    content = ""
    article = soup.find("article")
    if article:
        content = article.get_text(strip=True, separator=" ")
    else:
        paragraphs = soup.find_all("p")
        content = " ".join([p.get_text(strip=True) for p in paragraphs])

    

    return title,description,text

    
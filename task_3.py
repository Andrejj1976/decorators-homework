from datetime import datetime
from functools import wraps
import requests
from bs4 import BeautifulSoup

KEYWORDS = ['дизайн', 'фото', 'web', 'python']
URL = 'https://habr.com'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


def logger(path):
    def __logger(old_function):
        @wraps(old_function)
        def new_function(*args, **kwargs):
            call_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            result = old_function(*args, **kwargs)

            log_entry = (
                f"{call_time} | Функция: {old_function.__name__} | "
                f"Аргументы: args={args}, kwargs={kwargs} | "
                f"Результат: {result}\n"
            )

            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(log_entry)

            return result

        return new_function

    return __logger


@logger('habr_parser.log')
def parse_habr(url, keywords):
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article')
    matched_articles = []

    for article in articles:
        preview_text = article.text.lower()

        if any(word.lower() in preview_text for word in keywords):
            time_tag = article.find('time')
            date = (
                time_tag.get('title')
                if time_tag and time_tag.has_attr('title')
                else (time_tag.text.strip() if time_tag else 'Дата не найдена')
            )

            title_tag = article.find('h2')
            if title_tag and title_tag.find('a'):
                link_tag = title_tag.find('a')
                title = link_tag.text.strip()
                href = link_tag.get('href')
                link = f'https://habr.com{href}' if href.startswith('/') else href

                article_info = f'{date} – {title} – {link}'
                matched_articles.append(article_info)
                print(article_info)

    return matched_articles


if __name__ == '__main__':
    parse_habr(URL, KEYWORDS)
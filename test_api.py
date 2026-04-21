import requests

API_KEY = '5f71a29ec2a049b1b75b28ed15f54e05'
query = 'weather in india'
url = f'https://newsapi.org/v2/everything?q={query}&apiKey={API_KEY}&pageSize=5'

try:
    response = requests.get(url)
    print(f'Status Code: {response.status_code}')
    data = response.json()
    print(f'Total Results: {data.get("totalResults", 0)}')
    
    if data.get('articles'):
        print(f'Found {len(data["articles"])} articles')
        for i, article in enumerate(data['articles'][:3]):
            print(f'{i+1}. {article["title"][:100]}...')
            print(f'   Source: {article.get("source", {}).get("name", "Unknown")}')
    else:
        print('No articles found')
        
except Exception as e:
    print(f'Error: {e}')
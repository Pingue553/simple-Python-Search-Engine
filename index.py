import json
from bs4 import BeautifulSoup
import requests
import time



import nltk
from nltk.stem import PorterStemmer
#nltk.download('words')
#nltk.download('wordnet')
#nltk.download('omw-1.4')
from nltk.corpus import wordnet
#nltk.download('punkt')

# Shared request settings to avoid repeating headers/timeouts.
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = (5, 10)
DELAY = 0.1  # seconds
# Reuse connections and send a proper User-Agent to avoid 403s.
_session = requests.Session()
_session.headers.update(HEADERS)


def load_file(filepath):
    with open(filepath, 'r') as file:
        content = json.load(file)

    return content


def url_to_soup(url, i):
    try:
        response = _session.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        
        if i % 10 == 0:
            time.sleep(DELAY)  # Be polite and avoid overwhelming servers.

        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text()

        #print(text)
        return text

    except requests.exceptions.RequestException as e:
        print("Request failed:", e)
        return None


def index(file):
    index = []
    ps = PorterStemmer()
    english = set(wordnet.words())
    useless_words = set(['the', 'is', 'in', 'and', 'to', 'a', 'of', 'it', 'that', 'on', 'for', 'as', 'with', 'was', 'at', 'by', 'an', 'be', 'this', 'from', 'or', 'are', 'but', 'not', 'have', 'they', 'you', 'his', 'her', 'all', 'she', 'we', 'there', 'their', 'one', 'do', 'so', 'if', 'my', 'no', 'me', 'what', 'when', 'which', 'about', 'an'])
    addOn = set([
        'ing', 'ed', 'ly', 'es', 's', 'ment', 'ness', 'ful', 'less', 'ions', 'ity', 'ies', 'ive', 'al', 'or'
    ])
    
    for i in range(len(file)): #for i in range(len(file)):
        #print("Current range:", i)
        entry = file[i]

        try:
            print("working on", i, entry['url'])
            soup = url_to_soup(entry['url'], i) #url_to_soup(entry['url'])
            if soup is None:
                continue

            #print(type(soup))
            list_soup = list(soup.split()) #list of words


            words = {}
            for word in list_soup:
                word = word.lower()
                
                
                if word in useless_words:
                    continue

                elif not word.isalpha():
                    continue

                elif word[-3:] in addOn or word[-2:] in addOn or word[-4:] in addOn:
                    if word == 'language':  # exception
                        pass
                    
                    old = word
                    word = stem_word(word, ps, english)
                    #print(f"Stemmed from {old} ----> {word}")
                

                if word in words:
                    words[word] += 1
                else:
                    words[word] = 1

            index.append( 
                {
                    "url": entry['url'],
                    "title": entry['title'],
                    "words": words
                })

            print(f"Number of words in Number {i}, {entry['title']}: ", len(words))
        
        except Exception as e:
            print("Error:", e)
            continue

    dump(index)

    return


    # Sorts by value in reverse order
"""     sorted_items = sorted(words.items(), key=lambda item: item[1], reverse=True)
    sorted_dict = {k: v for k, v in sorted_items}
    print(sorted_dict) 
 """


def stem_word(word, ps, english):
    
    new = ps.stem(word)

    if new not in english:
        return word
    
    return new



def dump(data):
    with open("index.json", "w") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print("Index dumped to index.json")


file = load_file("links.json")

index(file)



import scrapy
import json

class MainSpider(scrapy.Spider):
    name = "main"


    visited_urls = set()  # Stocke les URLs déjà visitées
    found_urls = {}  # Stocke les URLs où le texte a été trouvé
    not_found_urls = set()  # Stocke les URLs où le texte n'a pas été trouvé

    text = input("Entrez le texte à rechercher : ")

    start_urls = eval(input("Entrez la liste des URLs à visiter (format \"['https://www.python.org/', 'https://docs.python.org/3/']\") : "))

    follow_links = 0
    while (follow_links != 1 and follow_links != 2):
        # Récupérer et suivre les nouveaux liens internes
        follow_links = int(input("Souhaitez-vous suivre les liens internes ? (1: Oui / 2: Non) : "))

    def parse(self, response):
        if response.url in self.visited_urls:
            return  # On ignore les pages déjà visitées
        self.visited_urls.add(response.url)  # On enregistre la page visitée

        # Extraction des paragraphes seulement
        texte_page = " ".join(response.css('body *::text').getall())
        occurrences = texte_page.lower().count(self.text.lower())

        if occurrences > 0:
            self.found_urls[response.url] = occurrences
        else:
            self.not_found_urls.add(response.url)

        # Récupérer et suivre les nouveaux liens internes si follow_links == 1
        if self.follow_links == 1:
            for link in response.css('a::attr(href)').getall():
                full_url = response.urljoin(link)  # Convertir en URL absolue
                if full_url not in self.visited_urls and self.is_valid_link(full_url):
                    yield response.follow(full_url, callback=self.parse, dont_filter=False)

    def is_valid_link(self, url):
        """ Filtrer les liens inutiles """
        return not any(x in url for x in ["#", "action=", "Special:", "Category:"])

    def closed(self, reason):

        # Créer le contenu à enregistrer dans le fichier JSON
        results = {
            "found_urls": [{"url": url, "occurrences": occurrences} for url, occurrences in sorted(self.found_urls.items(), key=lambda x: x[1], reverse=True)],
            "not_found_urls": [url for url in self.not_found_urls]
        }
        # Enregistrer dans un fichier JSON (écrasement du fichier existant)
        with open('results.json', 'w', encoding='utf-8') as file:
            json.dump(results, file, ensure_ascii=False, indent=4)

import subprocess

def run_scrapy_spider():
    # Exécuter la commande Scrapy
    subprocess.run(['scrapy', 'crawl', 'main.py'])

if __name__ == "__main__":
    run_scrapy_spider()

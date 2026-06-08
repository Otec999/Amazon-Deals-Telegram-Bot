"""
🔍 Amazon Deals Fetcher - Recupero offerte da Amazon
======================================================
Modulo per cercare e recuperare offerte da Amazon Italia.
Utilizza web scraping e fonti di dati aperte.
"""

import re
import json
import logging
import time
import random
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from urllib.parse import quote_plus, urlencode

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class AmazonDealsFetcher:
    """
    Recupera offerte da Amazon Italia.
    Supporta sia scraping diretto che fonti alternative.
    """

    # User-Agent per simulare un browser reale
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]

    BASE_URL = "https://www.amazon.it"
    API_HEADERS = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    def __init__(self, associate_tag: str = "", domain: str = "amazon.it", marketplace: str = "IT"):
        self.associate_tag = associate_tag
        self.domain = domain
        self.base_url = f"https://www.{domain}"
        self.marketplace = marketplace
        self.session = requests.Session()
        self.session.headers.update(self.API_HEADERS)

    def _get_random_headers(self) -> Dict:
        """Headers casuali per evitare blocchi."""
        return {
            **self.API_HEADERS,
            "User-Agent": random.choice(self.USER_AGENTS),
        }

    def _safe_request(self, url: str, max_retries: int = 3) -> Optional[requests.Response]:
        """Esegue una richiesta HTTP con retry e delay."""
        for attempt in range(max_retries):
            try:
                # Delay casuale tra le richieste
                time.sleep(random.uniform(1.5, 3.0))

                headers = self._get_random_headers()
                response = self.session.get(
                    url,
                    headers=headers,
                    timeout=30,
                    allow_redirects=True,
                )

                if response.status_code == 200:
                    return response
                elif response.status_code == 404:
                    logger.warning(f"Pagina non trovata: {url}")
                    return None
                elif response.status_code == 429:
                    # Troppe richieste - attendere più a lungo
                    wait_time = (attempt + 1) * 5
                    logger.warning(f"Rate limit. Attendo {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.warning(f"Status {response.status_code} per {url}")

            except requests.exceptions.Timeout:
                logger.warning(f"Timeout per {url} (tentativo {attempt + 1})")
                time.sleep(2)
            except requests.exceptions.ConnectionError:
                logger.warning(f"Errore connessione per {url} (tentativo {attempt + 1})")
                time.sleep(3)
            except Exception as e:
                logger.error(f"Errore richiesta {url}: {e}")
                time.sleep(2)

        return None

    def fetch_deals_from_homepage(self) -> List[Dict[str, Any]]:
        """
        Recupera offerte dalla homepage Amazon (offerte lampo, deal del giorno).
        """
        logger.info("Recupero offerte dalla homepage...")
        deals = []

        urls = [
            f"{self.base_url}/gp/goldbox",           # Offerte
            f"{self.base_url}/deals",                 # Tutte le offerte
            f"{self.base_url}/b?node=17254136031",    # Offerte lampo
        ]

        for url in urls:
            try:
                response = self._safe_request(url)
                if not response:
                    continue

                soup = BeautifulSoup(response.text, "lxml")

                # Cerca diversi pattern di offerte
                deal_elements = []

                # Pattern 1: div con attributo data-asin o data-deal
                deal_elements.extend(soup.select("[data-asin], [data-deal-id]"))

                # Pattern 2: div con classe deal
                deal_elements.extend(soup.select(".dealView, .dealCard, .a-box-deal"))

                # Pattern 3: Offerte lampo
                deal_elements.extend(soup.select(".gb-deal, .lightning-deal"))

                # Pattern 4: div con ruolo listitem
                deal_elements.extend(soup.select("[role='listitem']"))

                for element in deal_elements:
                    try:
                        deal = self._parse_deal_element(element)
                        if deal and deal.get("asin"):
                            # Verifica che non sia duplicato
                            if not any(d.get("asin") == deal["asin"] for d in deals):
                                deals.append(deal)
                    except Exception as e:
                        logger.debug(f"Errore parsing elemento deal: {e}")
                        continue

            except Exception as e:
                logger.error(f"Errore fetching {url}: {e}")
                continue

        logger.info(f"Trovate {len(deals)} offerte dalla homepage")
        return deals

    def fetch_deals_by_category(self, category: str, max_deals: int = 20) -> List[Dict[str, Any]]:
        """
        Recupera offerte per categoria specifica.
        """
        logger.info(f"Recupero offerte categoria: {category}")
        deals = []

        # Mappa delle categorie Amazon Italia
        category_urls = {
            "electronics": f"{self.base_url}/b?node=411663031&rh=n%3A411663031%2Cp_36%3A-1000000_50000",
            "computers": f"{self.base_url}/b?node=412657031&rh=n%3A412657031%2Cp_36%3A-1000000_50000",
            "home": f"{self.base_url}/b?node=509746&rh=n%3A509746%2Cp_36%3A-1000000_50000",
            "sports": f"{self.base_url}/b?node=524120031&rh=n%3A524120031%2Cp_36%3A-1000000_50000",
            "books": f"{self.base_url}/b?node=411664031&rh=n%3A411664031%2Cp_36%3A-1000000_50000",
            "toys": f"{self.base_url}/b?node=523970031&rh=n%3A523970031%2Cp_36%3A-1000000_50000",
            "fashion": f"{self.base_url}/b?node=409450031&rh=n%3A409450031%2Cp_36%3A-1000000_50000",
            "beauty": f"{self.base_url}/b?node=524130031&rh=n%3A524130031%2Cp_36%3A-1000000_50000",
            "garden": f"{self.base_url}/b?node=12799310031&rh=n%3A12799310031%2Cp_36%3A-1000000_50000",
            "food": f"{self.base_url}/b?node=599418031&rh=n%3A599418031%2Cp_36%3A-1000000_50000",
        }

        url = category_urls.get(category.lower())
        if not url:
            # URL generico per categoria non mappata
            url = f"{self.base_url}/s?k={quote_plus(category)}&s=price-desc-rank&rh=p_36%3A-1000000_50000"

        response = self._safe_request(url)
        if not response:
            return deals

        soup = BeautifulSoup(response.text, "lxml")

        # Pattern di ricerca prodotti
        product_elements = []

        # Pattern moderni Amazon
        product_elements.extend(soup.select("[data-component-type='s-search-result']"))
        product_elements.extend(soup.select(".s-result-item"))
        product_elements.extend(soup.select("[data-asin]"))

        # Pattern alternativi
        product_elements.extend(soup.select(".a-section.a-spacing-base"))
        product_elements.extend(soup.select(".puis-card-container"))

        seen_asins = set()
        for element in product_elements:
            if len(deals) >= max_deals:
                break

            try:
                deal = self._parse_product_element(element, category)
                if deal and deal.get("asin") and deal["asin"] not in seen_asins:
                    seen_asins.add(deal["asin"])
                    deals.append(deal)
            except Exception as e:
                logger.debug(f"Errore parsing prodotto: {e}")
                continue

        logger.info(f"Trovate {len(deals)} offerte per categoria '{category}'")
        return deals

    def _parse_deal_element(self, element) -> Optional[Dict[str, Any]]:
        """Parsing di un elemento offerta dalla pagina."""
        try:
            deal = {}

            # ASIN
            asin = element.get("data-asin") or element.get("data-deal-id")
            if not asin:
                return None
            deal["asin"] = asin.strip()

            # Titolo
            title_el = element.select_one(
                "h2, .a-size-medium, .a-color-base, .product-title, "
                "[data-rows], .a-text-normal"
            )
            if title_el:
                deal["title"] = title_el.get_text(strip=True)
            else:
                # Prova con attributo alt dell'immagine
                img = element.select_one("img")
                if img and img.get("alt"):
                    deal["title"] = img["alt"].strip()

            if not deal.get("title"):
                return None

            # Prezzi
            price_el = element.select_one(
                ".a-price-whole, .a-offscreen, .priceBlockBuyingPriceString, "
                "[data-a-color='price'], .a-price"
            )
            if price_el:
                price_text = price_el.get_text(strip=True)
                deal["discounted_price"] = self._parse_price(price_text)

            # Prezzo originale (barrato)
            orig_price_el = element.select_one(
                ".a-price.a-text-price, .priceBlockStrikePriceString, "
                "[data-a-strike], .a-text-strike"
            )
            if orig_price_el:
                orig_text = orig_price_el.get_text(strip=True)
                deal["original_price"] = self._parse_price(orig_text)

            # Sconto percentuale
            discount_el = element.select_one(
                ".a-badge-text, .savings-percentage, .deal-percent, "
                "[data-a-badge-label]"
            )
            if discount_el:
                discount_text = discount_el.get_text(strip=True)
                match = re.search(r'(\d+)', discount_text)
                if match:
                    deal["discount_percentage"] = int(match.group(1))

            # URL
            link_el = element.select_one("a.a-link-normal[href*='/dp/'], a[href*='/dp/']")
            if link_el:
                href = link_el.get("href", "")
                if href.startswith("/"):
                    href = self.base_url + href
                deal["product_url"] = href
                deal["affiliate_url"] = self._add_affiliate_tag(href)

            # Immagine
            img_el = element.select_one("img[src*='images/I/'], img[data-src*='images/I/']")
            if img_el:
                deal["image_url"] = img_el.get("src") or img_el.get("data-src")

            # Rating
            rating_el = element.select_one("[data-a-star-rating], .a-star-rating")
            if rating_el:
                rating_text = rating_el.get("data-a-star-rating") or rating_el.get_text(strip=True)
                match = re.search(r'([\d.]+)', str(rating_text))
                if match:
                    deal["rating"] = float(match.group(1))

            # Recensioni
            reviews_el = element.select_one(
                ".a-size-small.a-link-normal, .a-row.a-size-small span:last-child"
            )
            if reviews_el:
                reviews_text = reviews_el.get_text(strip=True)
                match = re.search(r'(\d[\d.,]*)', reviews_text)
                if match:
                    deal["reviews_count"] = int(match.group(1).replace(",", "").replace(".", ""))

            # Calcola sconto se non presente
            if deal.get("original_price") and deal.get("discounted_price"):
                if "discount_percentage" not in deal:
                    deal["discount_percentage"] = int(
                        ((deal["original_price"] - deal["discounted_price"]) / deal["original_price"]) * 100
                    )

            deal["currency"] = "EUR"
            deal["source"] = "amazon_homepage"

            return deal

        except Exception as e:
            logger.debug(f"Errore parsing deal element: {e}")
            return None

    def _parse_product_element(self, element, category: str = "") -> Optional[Dict[str, Any]]:
        """Parsing di un prodotto dalla pagina risultati."""
        try:
            product = {}
            product["category"] = category

            # ASIN
            asin = element.get("data-asin")
            if not asin:
                return None
            product["asin"] = asin.strip()

            # Titolo
            title_selectors = [
                "h2 a span", "h2 a", ".a-size-medium.a-color-base.a-text-normal",
                ".a-color-base.a-text-normal", "[data-rows] span:first-child",
                "img[alt]", "h2"
            ]
            for selector in title_selectors:
                title_el = element.select_one(selector)
                if title_el:
                    if title_el.name == "img":
                        product["title"] = title_el.get("alt", "")
                    else:
                        product["title"] = title_el.get_text(strip=True)
                    if product.get("title"):
                        break

            if not product.get("title"):
                return None

            # Prezzo intero
            whole_price = element.select_one(".a-price .a-price-whole")
            fraction_price = element.select_one(".a-price .a-price-fraction")

            # Prezzo attuale
            if whole_price:
                price_str = whole_price.get_text(strip=True)
                if fraction_price:
                    price_str += "." + fraction_price.get_text(strip=True)
                product["discounted_price"] = self._parse_price(price_str)

            # Prezzo originale (se c'è un prezzo barrato)
            orig_price_el = element.select_one(".a-price.a-text-price span.a-offscreen, .a-text-strike")
            if orig_price_el:
                orig_text = orig_price_el.get_text(strip=True)
                product["original_price"] = self._parse_price(orig_text)

            # Sconto badge
            badge = element.select_one(".a-badge-text, .savings-percentage")
            if badge:
                badge_text = badge.get_text(strip=True)
                match = re.search(r'(\d+)%', badge_text)
                if match:
                    product["discount_percentage"] = int(match.group(1))

            # Calcola sconto
            if product.get("original_price") and product.get("discounted_price"):
                if "discount_percentage" not in product:
                    product["discount_percentage"] = int(
                        ((product["original_price"] - product["discounted_price"]) / product["original_price"]) * 100
                    )

            # URL
            link_el = element.select_one("a.a-link-normal[href*='/dp/']")
            if link_el:
                href = link_el.get("href", "")
                if href.startswith("/"):
                    href = self.base_url + href
                product["product_url"] = href
                product["affiliate_url"] = self._add_affiliate_tag(href)

            # Immagine
            img_el = element.select_one("img.s-image, img[src*='images/I/']")
            if img_el:
                src = img_el.get("src") or img_el.get("data-src") or img_el.get("data-a-hires")
                if src and not src.startswith("data:"):
                    product["image_url"] = src

            # Rating
            rating_el = element.select_one("[data-a-star-rating]")
            if rating_el:
                rating_text = rating_el.get("data-a-star-rating", "")
                try:
                    product["rating"] = float(rating_text)
                except ValueError:
                    pass

            # Recensioni
            reviews_el = element.select_one(
                ".a-size-small .a-link-normal, "
                ".a-row.a-size-small span:not(.a-color-base):last-child"
            )
            if reviews_el:
                rev_text = reviews_el.get_text(strip=True)
                match = re.search(r'(\d[\d.,]*)', rev_text)
                if match:
                    product["reviews_count"] = int(match.group(1).replace(",", "").replace(".", ""))

            product["currency"] = "EUR"
            product["source"] = "amazon_search"

            return product

        except Exception as e:
            logger.debug(f"Errore parsing product element: {e}")
            return None

    def _parse_price(self, price_text: str) -> Optional[float]:
        """Converte testo prezzo in float."""
        if not price_text:
            return None

        # Rimuove simboli valuta e spazi
        cleaned = re.sub(r'[^\d.,]', '', price_text)

        if not cleaned:
            return None

        # Formato europeo (1.234,56)
        if ',' in cleaned and '.' in cleaned:
            if cleaned.rindex(',') > cleaned.rindex('.'):
                cleaned = cleaned.replace('.', '')
                cleaned = cleaned.replace(',', '.')
            else:
                cleaned = cleaned.replace(',', '')
        elif ',' in cleaned:
            cleaned = cleaned.replace(',', '.')

        try:
            return round(float(cleaned), 2)
        except ValueError:
            return None

    def _add_affiliate_tag(self, url: str) -> str:
        """Aggiunge il tag Amazon affiliate all'URL."""
        if not self.associate_tag:
            return url

        separator = "&" if "?" in url else "?"
        return f"{url}{separator}tag={self.associate_tag}"

    def search_deals_by_keyword(self, keyword: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Cerca offerte specifiche per parola chiave.
        """
        logger.info(f"Ricerca offerte per: '{keyword}'")
        deals = []

        params = {
            "k": keyword,
            "i": "amazon-global-store",
            "rh": "p_36:-1000000_50000",  # Prezzo sotto 500 EUR
            "s": "price-desc-rank",
            "ref": "nb_sb_noss",
        }

        url = f"{self.base_url}/s?{urlencode(params)}"

        response = self._safe_request(url)
        if not response:
            return deals

        soup = BeautifulSoup(response.text, "lxml")
        products = soup.select("[data-component-type='s-search-result'], .s-result-item, [data-asin]")

        seen_asins = set()
        for product in products:
            if len(deals) >= max_results:
                break

            asin = product.get("data-asin")
            if not asin or asin in seen_asins:
                continue
            seen_asins.add(asin)

            deal = self._parse_product_element(product, keyword)
            if deal and deal.get("title"):
                deals.append(deal)

        logger.info(f"Trovate {len(deals)} offerte per '{keyword}'")
        return deals

    def get_todays_best_deals(self) -> List[Dict[str, Any]]:
        """
        Recupera le migliori offerte del giorno.
        Combina offerte da homepage, goldbox e categorie principali.
        """
        logger.info("Recupero migliori offerte del giorno...")
        all_deals = []

        # 1. Offerte dalla homepage
        homepage_deals = self.fetch_deals_from_homepage()
        all_deals.extend(homepage_deals)

        # 2. Offerte dalle categorie principali
        main_categories = ["electronics", "computers", "home", "sports"]
        for cat in main_categories:
            cat_deals = self.fetch_deals_by_category(cat, max_deals=10)
            all_deals.extend(cat_deals)

        # 3. Deduplica per ASIN
        seen = set()
        unique_deals = []
        for deal in all_deals:
            asin = deal.get("asin")
            if asin and asin not in seen:
                seen.add(asin)
                unique_deals.append(deal)

        # 4. Ordina per sconto decrescente
        unique_deals.sort(
            key=lambda x: x.get("discount_percentage", 0) or 0,
            reverse=True
        )

        logger.info(f"Totale offerte uniche del giorno: {len(unique_deals)}")
        return unique_deals

    def fetch_deal_detail(self, asin: str) -> Optional[Dict[str, Any]]:
        """
        Recupera i dettagli di un'offerta specifica tramite ASIN.
        """
        url = f"{self.base_url}/dp/{asin}"
        response = self._safe_request(url)
        if not response:
            return None

        try:
            soup = BeautifulSoup(response.text, "lxml")
            deal = {"asin": asin}

            # Titolo
            title_el = soup.select_one("#productTitle, h1")
            if title_el:
                deal["title"] = title_el.get_text(strip=True)

            # Prezzi
            price_el = soup.select_one(
                ".a-price .a-offscreen, "
                ".priceToPay .a-price-whole, "
                "#corePriceDisplay_desktop_feature_div .a-price-whole"
            )
            if price_el:
                deal["discounted_price"] = self._parse_price(price_el.get_text(strip=True))

            # Prezzo originale
            orig_el = soup.select_one(
                ".a-text-price .a-offscreen, "
                ".basisPrice .a-offscreen"
            )
            if orig_el:
                deal["original_price"] = self._parse_price(orig_el.get_text(strip=True))

            # Sconto
            discount_el = soup.select_one(".savingsPercentage, .a-size-large")
            if discount_el:
                match = re.search(r'(\d+)%', discount_el.get_text(strip=True))
                if match:
                    deal["discount_percentage"] = int(match.group(1))

            if deal.get("original_price") and deal.get("discounted_price") and "discount_percentage" not in deal:
                deal["discount_percentage"] = int(
                    ((deal["original_price"] - deal["discounted_price"]) / deal["original_price"]) * 100
                )

            # Rating
            rating_el = soup.select_one("[data-hook='rating-out-of-text'], .a-star-rating")
            if rating_el:
                match = re.search(r'([\d.]+)', rating_el.get_text(strip=True))
                if match:
                    deal["rating"] = float(match.group(1))

            # Recensioni
            reviews_el = soup.select_one("#acrCustomerReviewText, [data-hook='total-review-count']")
            if reviews_el:
                match = re.search(r'(\d[\d.,]*)', reviews_el.get_text(strip=True))
                if match:
                    deal["reviews_count"] = int(match.group(1).replace(",", ""))

            # Immagine
            img_el = soup.select_one("#landingImage, #imgTagWrapperId img, [data-old-hires]")
            if img_el:
                deal["image_url"] = img_el.get("src") or img_el.get("data-old-hires")

            # Link
            deal["product_url"] = url
            deal["affiliate_url"] = self._add_affiliate_tag(url)
            deal["currency"] = "EUR"

            return deal

        except Exception as e:
            logger.error(f"Errore recupero dettagli per {asin}: {e}")
            return None

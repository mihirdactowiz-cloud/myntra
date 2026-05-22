import scrapy
from ..config import *
from gzip import decompress
from parsel import Selector
from ..items import MyntraItem


class ZiplinksSpider(scrapy.Spider):
    name = "ziplinks"
    allowed_domains = ["myntra.com"]
    
    def start_requests(self):
        url = "https://www.myntra.com/sitemap-index.xml.gz"
        yield scrapy.Request(url,method="GET",headers=DEFAULT_HEADERS,callback=self.parse)

    def parse(self, response):
        tree = Selector(decompress(response.body).decode("utf-8"))
        links = tree.xpath("//loc/text()").getall()
        for link in links:
            if 'xml.gz' in link:
                yield  scrapy.Request(link,method="GET",headers=DEFAULT_HEADERS,callback=self.parse)
            else:
               ItemData = MyntraItem()
               ItemData["product_url"] = link
               yield ItemData
        

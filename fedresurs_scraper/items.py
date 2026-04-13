import scrapy

class BankruptcyItem(scrapy.Item):
    id = scrapy.Field()
    inn = scrapy.Field()
    case_number = scrapy.Field()
    publish_date = scrapy.Field()

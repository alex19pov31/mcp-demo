from langchain_core.tools import tool
from requests import get, Response
from xml.etree import ElementTree
from datetime import date
from fastmcp import FastMCP


def setup_currency_mcp(server: FastMCP):
    @server.tool
    def actual_currency_rate(currency_code: str) -> float:
        """
        Возвращает курс валюты относительно рубля по коду валюты на текущую дату
        
        Args:
            currency_code (str): Код валюты
            
        Returns:
            float: Курс валюты относительно рубля
        """
        return __get_currency_rate(currency_code, date.today())

    @server.tool
    def currency_rate(currency_code: str, currency_date: date) -> float:
        """
        Возвращает курс валюты относительно рубля по коду валюты на указанную дату

        Args:
            currency_code (str): Код валюты
            currency_date (date): Дата курса валюты
            
        Returns:
            float: Курс валюты относительно рубля
        """
        return __get_currency_rate(currency_code, currency_date)


def __get_currency_rate(currency_code: str, currency_date: date) -> float:
    resp: Response = get("https://www.cbr.ru/scripts/XML_daily.asp?date_req={formated_date}".format(formated_date=currency_date.strftime("%d/%m/%Y")))
    if resp.status_code != 200:
        return 0.0
    
    data: str = str(resp.content, encoding=resp.encoding)
    root = ElementTree.fromstring(data)
    for currency in root.findall('Valute'):
        current_code: str = currency.find('CharCode').text
        if current_code.upper() != currency_code.upper():
            continue

        
        return float(currency.find("VunitRate").text.replace(',', '.'))
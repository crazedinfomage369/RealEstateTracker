"""
Module: models.py
Author: crazedinfomage369
Description: SP1 - OOP class hierarchy V3.0 (Precise Location & Dates, Unit: Billion VND).
"""
from abc import ABC, abstractmethod
from datetime import datetime

class Property(ABC):
    def __init__(self, title, total_price, area, full_address, district, link, listing_date=None):
        self.title = title
        self.total_price = float(total_price)
        self.area = float(area)
        self.full_address = full_address
        self.district = district
        self.link = link
        self.listing_date = listing_date if listing_date else datetime.now().strftime("%Y-%m-%d")
        
        # Tự động quy đổi ra Triệu VND/m²
        if self.area > 0 and self.total_price > 0:
            self.price_per_m2 = round((self.total_price * 1000) / self.area, 2)
        else:
            self.price_per_m2 = 0.0

    @abstractmethod
    def get_property_type(self):
        pass

    def to_dict(self):
        return {
            "type": self.get_property_type(),
            "title": self.title,
            "total_price": self.total_price,
            "area": self.area,
            "price_per_m2": self.price_per_m2,
            "full_address": self.full_address,
            "district": self.district,
            "listing_date": self.listing_date,
            "link": self.link
        }

class Apartment(Property):
    def get_property_type(self): return "Apartment"

class House(Property):
    def get_property_type(self): return "House"

class Land(Property):
    def get_property_type(self): return "Land"
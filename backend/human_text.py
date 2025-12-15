import time
import random

class HumanTyping:
    """Simulates human-like typing behavior"""
    
    @staticmethod
    def type_like_human(element, text, min_delay=0.05, max_delay=0.2):
       
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(min_delay, max_delay))
    
    @staticmethod
    def random_pause(min_time=1, max_time=3):
        """Random pause to simulate human thinking time"""
        time.sleep(random.uniform(min_time, max_time))

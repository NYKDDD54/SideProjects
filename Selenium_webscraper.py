import os
from signal import SIGINT
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from telebot.credentials import bot_token, bot_token2, chat_id
import telegram
import multiprocessing as mp
import time
from datetime import datetime
import re
from walletFilterList import wallet_filter_list

TOKEN = bot_token
chat_id = chat_id
bot = telegram.Bot(token=TOKEN)
new_listing_bot = telegram.Bot(token=bot_token2)
os.environ['PATH'] += r"C:/SeleniumDriver"
options = webdriver.ChromeOptions()
service = Service("C:/SeleniumDriver/chromedriver.exe")
options.add_experimental_option("excludeSwitches", ["enable-logging"])
options.add_argument("--headless=new")
driver = webdriver.Chrome(options=options, service=service)
driver.command_executor.set_timeout(10)

def checkDevWallet(link, send_window):
    while True:
        try:
            driver.switch_to.new_window('tab')
            driver.get(link)
            driver.implicitly_wait(5)
            WebDriverWait(driver, 1, 0.1).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                "div.hidden div div.flex.gap-1.text-xs button")))
            dev_button = driver.find_element(By.CSS_SELECTOR, 
                "div.hidden div div.flex.gap-1.text-xs button")
            dev_button.click()
            driver.implicitly_wait(5)
            wallet = driver.find_element(By.CSS_SELECTOR, ".border-slate-600")
            wallet = wallet.get_attribute("textContent")
            driver.close()
            driver.switch_to.window(send_window)
            return wallet
        except:
            pass

def childElementCount():
    while True:
        try:
            WebDriverWait(driver, 0.05, 0.001).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                ".text-gray-400.gap-4")))
            child_element_count = driver.find_element(By.CSS_SELECTOR, 
                ".text-gray-400.gap-4")
            child_element_count = int(child_element_count.get_attribute("childElementCount")) + 1
            return child_element_count
        except:
            pass

def checkSocial():
    timer = 0
    while True:
        try:
            WebDriverWait(driver, 0.06, 0.05).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
            "div.text-gray-400 div.flex.gap-4")))
            social = driver.find_element(By.CSS_SELECTOR, 
            "div.text-gray-400 div.flex.gap-4")
            social = int(social.get_attribute("childElementCount"))
            print("Check_social executed")
            return social
        except:
            timer += 1
            if timer == 2:
                social = 0
                print("Check_social executed")
                return social

def checkDevHolding():
    timer = 0
    while True:
        try:
            WebDriverWait(driver, 0.11, 0.05).until(EC.presence_of_element_located((By.XPATH, 
                "//a[text()[contains(.,'dev')]]/following-sibling::div[1]")))
            dev_holding = driver.find_element(By.XPATH, 
                "//a[text()[contains(.,'dev')]]/following-sibling::div[1]")
            dev_holding = dev_holding.get_attribute('textContent')
            dev_holding = float(dev_holding.replace('%', ''))
            print("Dev_holding executed")
            return dev_holding
        except:
            timer += 1
            if timer == 4:
                dev_holding = float(0.0)
                print("Dev_holding executed")
                return dev_holding

def checkRaydium():
    timer = 0
    while True:
        try:
            WebDriverWait(driver, 0.11, 0.1).until(EC.presence_of_element_located((By.XPATH, 
                "//div[contains(text(),'when the market')]")))
            sol = driver.find_element(By.XPATH, 
                "//div[contains(text(),'when the market')]")
            sol = sol.get_attribute('textContent')
            sol = re.search(r'(\d\d\.\d{0,3})|(\d\.\d{0,3})| (\d{1,2}) ', sol)
            float_sol = float(sol.group(0))
            print("checkRaydium executed")
            return float_sol
        except:
            timer += 1
            if timer == 10:
                print("checkRaydium executed with exception")
                float_sol = float(85)
                return float_sol
    
def getTimeCreated(current_time):
    while True:
        try:
            WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                "div.space-x-8 div.flex.gap-1 div.text-slate-400")))
            date = driver.find_element(By.CSS_SELECTOR, 
                "div.space-x-8 div.flex.gap-1 div.text-slate-400")
            date = date.get_attribute('textContent')
            date = date.replace(', ',':')
            dt = datetime.strptime(date, '%m/%d/%Y:%I:%M:%S %p')
            dt_now = datetime.strptime(current_time, "%Y:%m:%d:%H:%M:%S")
            created = str(dt_now - dt)
  
            if created[0] == '0':
                created = re.sub(r'^([0:]*)', '', created)
                created = created.replace(":", "m ") + "s ago"
                created = re.sub(r'( 0\D| 0)',' ', created)
                if created[0] == '0':
                    created = re.sub(r'^([0:]*)', '', created)
                    created = re.sub(r'(\s[0])', '', created)
            else:
                created = re.sub(r'^([^:]*)\:([^:]*)\:' , r'\1h \2m ', created) + "s ago"
                created = re.sub(r'( 0\D| 0)',' ', created)
                created = created.replace("  ", ' ')
            
            return created
        
        except:
            driver.refresh()
            time.sleep(3)

def getMarketCap():
    timer = 0
    while True:
        try:
            WebDriverWait(driver, 0.35, 0.3).until(EC.presence_of_element_located((By.XPATH, 
                "//div[@class='flex space-x-8 mt-4']//div[contains(text(),'Market')]")))
            str_m_cap = driver.find_element(By.XPATH,
                "//div[@class='flex space-x-8 mt-4']//div[contains(text(),'Market')]")
            str_m_cap = str_m_cap.get_attribute('textContent')
            float_m_cap = float(str_m_cap.replace('Market cap: $', '').replace(',', ''))
            if (float_m_cap != 0):
                print("getMarketCap executed")
                return float_m_cap
            else:
                timer += 1
                driver.refresh()
                time.sleep(1)
                if (timer == 3):
                    print("getMarketCap executed with exception")
                    return 99999
        except:
            pass

def getPic():
    while True:
        try:
            WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                "div.flex-col div.relative.items-start.gap-3 img")))
            photo = driver.find_element(By.CSS_SELECTOR, 
                "div.flex-col div.relative.items-start.gap-3 img")
            photo = photo.get_attribute('src')
            print("Pic executed")
            return photo
        except:
            pass
        
def getDescription():
    while True:
        try:
            WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                "div.items-start div.text-xs.text-gray-400")))
            str_description = driver.find_element(By.CSS_SELECTOR, 
                "div.items-start div.text-xs.text-gray-400")
            str_description = "📄 Description: " + str_description.get_attribute('innerHTML')
            str_description = str_description.replace(str_description[200:], '')
            print("Description executed")
            return str_description
        except:
            pass
        
# def Progress():
#     while True:
#         try:
#             WebDriverWait(driver, 5).until(EC.presence_of_element_located(
#                 (By.CSS_SELECTOR, ".text-sm.text-gray-400.mb-1")))
#             for str_curveProgress in driver.find_elements(By.CSS_SELECTOR, ".text-sm.text-gray-400.mb-1"):
#                 str_curveProgress = str_curveProgress.get_attribute('textContent')
#                 str_curveProgress = str_curveProgress.replace('bonding curve p', '📉        P')
#                 print("Progress executed")
#                 return str_curveProgress
#         except:   
#             pass
        
def getTicker():
    while True:
        try:
            WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                "div.space-x-8 div.text-slate-300 div.font-bold.text-sm")))
            ticker = driver.find_element(By.CSS_SELECTOR, 
                "div.space-x-8 div.text-slate-300 div.font-bold.text-sm")
            ticker = "📝               Name: " + ticker.get_attribute('innerHTML')
            ticker = ticker.replace('ticker: ','\n📊              Ticker: ').replace('(','').replace(')', '')
            print("Ticker executed")
            return ticker
        except:
            driver.refresh()
            time.sleep(1)
        
def worker(link_list):
    link = str(link_list)
    start_time = datetime.now().strftime("%Y:%m:%d:%H:%M:%S")
    start_time = datetime.strptime(start_time, "%Y:%m:%d:%H:%M:%S")
    driver.get(link)
    ca = link.replace('https://www.pump.fun/', '')
        
    while True:
        current_time = datetime.now().strftime("%Y:%m:%d:%H:%M:%S")
        str_time_created = getTimeCreated(current_time)
        
        float_m_cap = getMarketCap()
        float_sol = checkRaydium()
        float_devholding = checkDevHolding()
        str_devholding = "💰  Dev Holding: " + str(float_devholding) + "%"
        pid = mp.current_process().pid

        print("Worker executed    PID: ", pid," Pooled SOL:", float_sol," Dev:",float_devholding," CA:",ca)
            
        if float_devholding == 0 or float_devholding > 40:
            driver.quit()
            pid = mp.current_process().pid
            os.kill(pid, SIGINT)
            return
         
        elif float_sol >= 0:
            photo = getPic()
            str_ticker = getTicker()
            str_description = getDescription()
            str_sol = " (" + str(float_sol) + " SOL)"
            str_m_cap = str(float_m_cap)
            str_m_cap = "📈    Market cap: $" + str_m_cap
            str_time_created = "⌛          Created: " + str_time_created 
            message = (str_ticker  + "\n" + 
                       str_m_cap + str_sol + "\n" + 
                       str_time_created + "\n" + 
                       str_devholding +
                       "\n🏠 Contract Address: `" + ca + "`\n\n" + 
                       str_description + "\n\n" + link)
            
            parse_message = "*" + re.sub(r'[_[\]()~>#\+\-=|{}.!]', lambda x: '\\' + x.group(), message) + "*"
            bot.send_photo(chat_id=chat_id, 
                           photo=photo, 
                           caption=parse_message, 
                           parse_mode=telegram.ParseMode.MARKDOWN_V2)
            driver.quit()
            pid = mp.current_process().pid
            os.kill(pid, SIGINT)
            return
        time.sleep(2)
        
def getKOTH(link_list):
    driver.get('https://www.pump.fun/board')
    driver.implicitly_wait(10)
    
    while True:
        try:
            driver.refresh()
            WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.XPATH, 
                "/html/body/main/div/div[1]/div/a")))
            link = driver.find_element(By.XPATH, 
                "/html/body/main/div/div[1]/div/a")
            link = link.get_attribute('href')
            copy_link_list = link_list
            copy_link_list[1] = link
            link_list = copy_link_list
            pid = mp.current_process().pid
            print("getKOTH executed   PID: ", pid)

            time.sleep(7)
        except:
            driver.refresh()
            time.sleep(3)
            
def send(link, original_window):
    link = str(link)
    driver.switch_to.new_window('tab')
    driver.get(link)
    send_window = driver.current_window_handle

    ca = link.replace('https://www.pump.fun/', '')
    current_time = datetime.now().strftime("%Y:%m:%d:%H:%M:%S")
    str_time_created = getTimeCreated(current_time)
    float_m_cap = getMarketCap()
    str_ticker = getTicker()
    float_sol = checkRaydium()
    float_devholding = checkDevHolding()
    wallet = checkDevWallet(link, send_window)
    print(wallet)
    #6000 6.5
    if float_m_cap < 7000 or float_sol < 7 or float_devholding == 0 or float_devholding > 35 or wallet in wallet_filter_list:
        # split_ticker = str_ticker.split("\n")
        # print("Split executed")
        # split_ticker[0] = re.sub(r"([^\w:])", "", split_ticker[0])
        # split_ticker[1] = re.sub(r"([^\w:])", "", split_ticker[1])
        # print("Split fully executed")
        
        try:
            str_sol = " (" + str(float_sol) + " SOL)"
            new_ticker = str_ticker.replace("📝               ", "").replace("📊              ", "")
            print("Replace executed")
            split_ticker = new_ticker.split("\n")
            f = open(r"C:\Users\User\Downloads\Logs\Pumpfun_log.txt", "a")
            log = ("Filtered - " + current_time + " " + "%-40s|" %split_ticker[0] + "%-20s" %split_ticker[1] +
                " |Market Cap: %-9s" %str(float_m_cap) + "%13s" %str_sol +
                " |Dev_Holding: %-5s" %str(float_devholding) + " |CA: " + ca + "\n")
            print("Log executed - Filtered")
            f.write(log)
            print("Write executed")
            f.close()
        except:
            print("Logging failed. Filtered - CA: %s" %ca)
        
        # time.sleep(0.05)
        # driver.get("https://www.pump.fun/board")
        # time.sleep(0.05)
        # creationTimePage()
        # time.sleep(0.1)
        driver.close()
        driver.switch_to.window(original_window)
        return
    
    photo = getPic()
    str_devholding = "💰  Dev Holding: " + str(float_devholding) + "%"
    social = checkSocial()
    pid = mp.current_process().pid
    str_description = getDescription()
    print("New executed    PID: ", pid," Pooled SOL:", float_sol," Dev:",float_devholding," CA:",ca)
    str_sol = " (" + str(float_sol) + " SOL)"
    str_m_cap = str(float_m_cap)
    str_m_cap = "📈    Market cap: $" + str_m_cap
    str_time_created = "⌛          Created: " + str_time_created 
    print("Before message executed")
    message = (str_ticker  + "\n" + str_m_cap + str_sol + "\n" + 
               str_time_created + "\n" + str_devholding +
               "\n🎨           Social: " + str(social) +
               "\n🏠 Contract Address: `" + ca + "`\n\n" + 
               str_description + "\n\n" + link)
    print("Message executed")
    parse_message = "*" + re.sub(r'[_[\]()~>#\+\-=|{}.!]', lambda x: '\\' + x.group(), message) + "*"
    print("Parse executed")
    try:
        new_listing_bot.send_photo(chat_id=chat_id, 
                                   photo=photo, 
                                   caption=parse_message, 
                                   parse_mode=telegram.ParseMode.MARKDOWN_V2)
        print("Sent to TG")
    except:
        print("Failed to send to TG")
        f = open(r"C:\Users\User\Downloads\Logs\Pumpfun_log.txt", "a")
        f.write("  Failed - %-137s |CA: %s\n" %(current_time, ca))
        f.close()

    try:
        new_ticker = str_ticker.replace("📝               ", "").replace("📊              ", "")
        print("Replace executed")
        split_ticker = new_ticker.split("\n")
        f = open(r"C:\Users\User\Downloads\Logs\Pumpfun_log.txt", "a")
        log = ("    Sent - " + current_time + " " + "%-40s|" %split_ticker[0] + "%-20s" %split_ticker[1] +
                " |Market Cap: %-9s" %str(float_m_cap) + "%13s" %str_sol +
                " |Dev_Holding: %-5s" %str(float_devholding) + " |CA: " + ca + "\n")
        print("Log executed - Sent")
        f.write(log)
        print("Write executed")
        f.close()
    except:
        print("Logging failed. Sent - CA: %s" %ca)

    driver.close()
    driver.switch_to.window(original_window)
    return
    
def creationTimePage():
    while True:
        try:
            WebDriverWait(driver, 3, 0.2).until(EC.presence_of_element_located((By.XPATH, 
                "/html/body/main/div/div[3]/div[1]/div[2]/div[2]/div[1]/div[3]")))
            show_animations_button = driver.find_element(By.XPATH,
                "/html/body/main/div/div[3]/div[1]/div[2]/div[2]/div[1]/div[3]")
            time.sleep(0.05)
            show_animations_button.click()
            WebDriverWait(driver, 3, 0.2).until(EC.presence_of_element_located((By.XPATH, 
                "//button[@aria-label='Sort']")))
            dropdown_button = driver.find_element(By.XPATH, 
                "//button[@aria-label='Sort']")
            time.sleep(0.1)
            dropdown_button.click()
            creation_time_button = driver.find_element(By.XPATH, 
                "//*[text()[contains(.,'sort: creation time')]]")
            time.sleep(0.1)
            creation_time_button.click()
            time.sleep(0.5)
            return
        except:
            pass

def newListing():
    sent_list = []
    previous_count = 0
    next_count = 0
    driver.get("https://www.pump.fun/board")
    driver.implicitly_wait(5)
    original_window = driver.current_window_handle
    try:
        ready_button = driver.find_element(By.CSS_SELECTOR, 
            "button.inline-flex")
        ready_button.click()
    except:
        pass
    creationTimePage()
    
    while True:
        i = 1
        driver.implicitly_wait(5)
        try:
            WebDriverWait(driver, 0.5, 0.1).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
            "div.grid.gap-6 div.gap-1.grid.h-fit div.text-green-300")))
        except:
            print("Except encountered")
            driver.refresh()
            time.sleep(1)

        child_element_count = childElementCount()
        try:
            while i < child_element_count:
                selector_m_cap = ".grid.grid-col-1>a:nth-child(" + str(i) + ") div div div.text-green-300"
                WebDriverWait(driver, 0.15, 0.01).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                    selector_m_cap)))
                m_cap = driver.find_element(By.CSS_SELECTOR, selector_m_cap)
                m_cap = m_cap.get_attribute("innerText")
                float_m_cap = float(re.sub(r'[a-zA-Z]|:| |\\|\[|\]', '', m_cap)) * 1000
                selector_link = ".grid.grid-col-1>a:nth-child(" + str(i) + ")"
                WebDriverWait(driver, 0.1, 0.005).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                    selector_link)))
                link = driver.find_element(By.CSS_SELECTOR, selector_link)
                link = link.get_attribute("href")
                i += 1
                #6000
                if float_m_cap > 7000 and link not in sent_list:
                    sent_list.append(link)
                    send(link, original_window)
                    child_element_count = childElementCount()
                if len(sent_list) > 40:
                    sent_list = sent_list[20:]
        except:
            pass

        try:
            WebDriverWait(driver, 0.15, 0.01).until(EC.presence_of_element_located((By.CSS_SELECTOR, 
                ".flex.justify-center.space-x-2.text-slate-50 span")))
            page = driver.find_element(By.CSS_SELECTOR, 
                ".flex.justify-center.space-x-2.text-slate-50 span")
            page = int(page.get_attribute("innerText"))
            pid = mp.current_process().pid
            print("New executed       PID:  %i  Page: %i" %(pid ,page))
        except:
            pass
        
        try:
            if page == 1 or page < 3 and next_count > previous_count:
                next_button = driver.find_element(By.CSS_SELECTOR, 
                    "div.justify-center.space-x-2 :nth-child(3)")
                next_button.click()
                next_count += 1
                previous_count = 0
                time.sleep(0.8)
        except:
            pass
        try:    
            if page == 3 or previous_count > next_count:
                previous_button = driver.find_element(By.CSS_SELECTOR, 
                    "div.justify-center.space-x-2 :nth-child(1)")
                previous_button.click()
                previous_count += 1
                next_count = 0
                time.sleep(0.8)
        except:
            pass
        
if __name__ == '__main__':
    link_list = mp.Manager().list()
    link_list.append("placeholder1")
    link_list.append("placeholder2")
    p1 = mp.Process(target=getKOTH, args=(link_list,))
    p1.start()
    p2 = mp.Process(target=newListing)
    p2.start()
    print("New listing executed")
    time.sleep(6)
    while True:
        pid = mp.current_process().pid
        print("Main executed      PID: ", pid)
        if link_list[0] != link_list[1]:
            p3 = mp.Process(target=worker, args=(link_list[1],))
            p3.start()
            link_list[0] = link_list[1]
            time.sleep(6.5)
        else:
            time.sleep(6.5)
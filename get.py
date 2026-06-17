import requests as rq
from tkinter import simpledialog
from bs4 import BeautifulSoup

#set up the agent
agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

#get all of the good extensions
good_ex = set()
for l in rq.get("https://publicsuffix.org/list/public_suffix_list.dat").text.splitlines():
    l = l.strip()
    #do not look at comments
    if l and not l.startswith("//"):
        #add the good extensions
        good_ex.add(f".{l}")

#start the session
with rq.Session() as sesh:
    #update the headers
    sesh.headers.update({"User-Agent": agent})
    #find the website the user wants to go to
    page = input("what is the website you want to go to? ")
    #ask the user if they wa to download the html
    down = input("do you want to down load the html [y/n] ")
    #check if the url has https in it
    if not page.startswith("https://"):
        page = f"https://{page}"
        if not page.endswith(tuple(good_ex)):
            page = f"{page.strip(" ")}.com"
    #get the web page
    res = sesh.get(page)
    #define this so we can change it
    res_text = res.text

    #get the soup
    soup = BeautifulSoup(res.text, "html.parser")
    #find the scripts
    scripts = soup.find_all("script")
    #find which ones need to be edited
    for s in scripts:
        #get the url
        s_url = s.get("src")
        #checl if there is something on the line
        if s_url:
            #check if it is a file path
            if s_url.endswith("/"):
                ps_url = s_url #this means past s_url
                if page.endswith('/'):
                    s_url = f"{page.rstrip('/')}{s_url}"
                else:
                    s_url = f"{page}{s_url}"
                res_text = res_text.replace(ps_url, s_url)
    #now we do the css
    #find the links
    links = soup.find_all("link", rel="stylesheet")
    #find the links that need to be edited
    for l in links:
        c_url = l.get("href")
        #check if the line has something on it
        if c_url:
            #check if the line is a file path
            if c_url.endswith("/"):
                pc_url = c_url #the means past c_url
                if page.endswith('/'):
                    c_url = f"{page.rstrip('/')}{c_url}"
                else:
                    c_url = f"{page}{c_url}"
                #replace the other path
                res_text = res_text.replace(pc_url, c_url)

    #download the file
    if down == "y":
        filename = simpledialog.askstring("Input", "what is your filename?")
        with open(f"html/{filename}.html", "w", encoding="utf-8") as f:
            f.write(res_text)
    print(res_text)
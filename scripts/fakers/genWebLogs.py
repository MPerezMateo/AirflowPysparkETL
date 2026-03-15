import os
import random
import ipaddress
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

COUNTRY_RANGES = {
    "Spain": ["80.24.0.0", "2.136.0.0", "176.80.0.0", "95.16.0.0"],
    "USA": ["3.0.0.0", "12.0.0.0", "15.0.0.0", "24.0.0.0", "63.0.0.0"],
    "Mexico": ["187.128.0.0", "201.120.0.0", "189.128.0.0", "187.192.0.0"],
    "Japan": ["1.72.0.0", "14.0.0.0", "126.0.0.0", "60.32.0.0"],
    "Brazil": ["177.0.0.0", "179.0.0.0", "186.192.0.0", "187.0.0.0"],
    "Germany": ["2.160.0.0", "79.192.0.0", "91.0.0.0", "93.192.0.0"],
    "UK": ["2.24.0.0", "25.0.0.0", "31.64.0.0", "51.0.0.0"],
    "France": ["2.0.0.0", "77.128.0.0", "78.112.0.0", "92.128.0.0"],
    "China": ["1.12.0.0", "14.128.0.0", "27.0.0.0", "36.0.0.0", "101.0.0.0"],
    "India": ["1.38.0.0", "14.96.0.0", "27.56.0.0", "49.12.0.0"],
    "Canada": ["24.200.0.0", "64.112.0.0", "96.125.0.0", "184.144.0.0"]
}

userToIp = {}

def getFixedIpToUser(user):
    # If not assigned, we map user to IP
    if user not in userToIp:
        country = random.choice(list(COUNTRY_RANGES.keys()))
        cidr = random.choice(COUNTRY_RANGES[country])
        userToIp[user] = cidr
    return userToIp[user]

def getRandomTimestamp(daysBack=30): 
    # Given a time limit, we will generate uniformly random timestamps between now and those days back
    secondsLimit = daysBack * 24 * 60 * 60
    secondsBack = random.randint(0, secondsLimit)
    
    return (datetime.now() - timedelta(seconds=secondsBack)).strftime("[%d/%b/%Y:%H:%M:%S +0000]")

nLines = 1000

outputDir = "/opt/airflow/assets/outputs"
os.makedirs(outputDir, exist_ok=True)
outputPath = os.path.join(outputDir, "webLogs.txt")

# userNames = [fake.user_name() for _ in range(1, 50)]
methods = ["GET", "POST", "PUT", "PATCH", "DELETE"]
resources = ["/products", "/catalog", "/order/checkout", "/login", "/api/v1/prices", "/dashboard"] # Here we fake the website pages
statusCodes = [200, 201, 404, 500, 302]

userAgents = [
    # --- Windows Desktop (Chrome, Edge, Firefox) ---
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 Edg/123.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",

    # --- Apple Desktop (Safari, Chrome) ---
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",

    # --- Mobile (iOS & Android) ---
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPad; CPU OS 17_4_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Mobile/15E148 Safari/604.1",

    # --- Bots & Crawlers ---
    "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "Mozilla/5.0 (compatible; SemrushBot/7~bl; +http://www.semrush.com/bot.html)",
    "python-requests/2.31.0", # Common script/API user agent
]

def genLogLine(users):
    if not users: # If no passed, we set normal users
        raise ValueError("Users list is empty. Expected B2B generated users.")
    user = random.choice(users)
    ip = getFixedIpToUser(user)
    time = getRandomTimestamp(90)
    met = random.choices(methods, weights=[80, 10, 5, 3, 2])[0] # More likely gets, then posts, then puts and so on...
    req = f"{met} {random.choice(resources)} HTTP/1.1"
    code = random.choice(statusCodes)
    size = random.randint(100, 5000)
    userAgent = random.choice(userAgents)

    return f'{ip} - {user} {time} "{req}" {code} {size} "https://testWebsite.com/" "{userAgent}"\n'

def genWebLogs(users):
    with open(outputPath, "w") as f:
        for _ in range(nLines):
            f.write(genLogLine(users))

    print("Weblogs generated successfully!")
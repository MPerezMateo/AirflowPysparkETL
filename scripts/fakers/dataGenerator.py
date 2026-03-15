from genB2BData import genB2BData
from genMarketingLeads import generateMarketingLeads
from genWebLogs import genWebLogs

users, companies = genB2BData()
genWebLogs(users)
generateMarketingLeads(companies)
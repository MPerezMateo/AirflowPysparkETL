from faker import Faker
import psycopg2
import random
from datetime import timedelta, datetime
from faker_food import FoodProvider
import numpy as np

fake = Faker("es_AR")
fake.add_provider(FoodProvider)

connection = {
    "host": "postgres_source",
    "database": "b2b_db",
    "user": "miguel_admin",
    "password": "password123",
    "port": "5432"
}

def genB2BData():
    names = []
    companies = []
    try:
        conn = psycopg2.connect(**connection)
        cur = conn.cursor()
        print("--- Connected to the B2B Database")

        custs = [] # We save the cust id to make sure we will cross the data w other tables
        for _ in range(60):
            id = fake.unique.numerify(text = "######")
            name = random.choice([fake.first_name_male(), fake.first_name_female(), fake.first_name_nonbinary()])
            names.append(name)
            dateBirth = fake.date_of_birth(minimum_age=18, maximum_age=70)
            cur.execute("INSERT INTO customers (id, full_name, birth_date) VALUES (%s, %s, %s)", (id, name, dateBirth))
            custs.append(id)
        print("Created Customers")
        comps = []
        supps = []
        for _ in range(15):
            cuit = fake.unique.numerify(text='###########')
            name = fake.company() # we could restrict company name uniqueness.
            companies.append(name)
            is_supplier = random.choice([True, False])
            cur.execute("INSERT INTO companies (cuit, name, is_supplier) VALUES (%s, %s, %s)", (cuit, name, is_supplier))
            comps.append(cuit)
            if is_supplier: supps.append(cuit)
        print("Created Companies")

        for cuit in supps:
            id = fake.unique.numerify(text = "######")
            cur.execute("INSERT INTO suppliers (id, cuit) VALUES (%s, %s)", (id, cuit))

        prods = []
        for _ in range(250):
            id = fake.unique.numerify(text = "######")
            sup_cuit = random.choice(supps)
            name = random.choice([fake.dish(), fake.fruit(), fake.vegetable(), fake.ingredient(), fake.spice()]) # Its called whatever
            description = fake.text(max_nb_chars=50)
            cur.execute("INSERT INTO products (id, name, description, supplier_cuit) VALUES (%s, %s, %s, %s)", 
                                              (id, name, description, sup_cuit))
            prods.append(id)
        print("Created Products")

        catalog = {}
        for cuit in comps:
            # each company will pick around 7 to 15 prods in their catalog 
            selection = random.sample(prods, k=random.randint(7, 15))
            for p_id in selection:
                id = fake.unique.numerify(text = "######")
                price = round(max(1, random.lognormvariate(2.2, 0.8)), 2) # we simulate distribution log normal (big scale in real) of a classic supermarket (mu and sigma could be changed to other market sectors) But no item will be lower than one.
                cur.execute("INSERT INTO catalog (id, cuit, product_id, price) VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING", 
                                                 (id, cuit, p_id, price))
                catalog[(cuit, p_id)] = price
        print("Created catalog")

        orders = []
        for _ in range(350):
            id = fake.unique.numerify(text = "######")
            cuit = random.choice(comps)
            cust = random.choice(custs)
            date = datetime.now() - timedelta(days=random.randint(1, 90)) # we fake purchases imputed between yesterday and 3 months ago

            cur.execute("INSERT INTO orders (id, cuit, customer_id, order_date) VALUES (%s, %s, %s, %s)", (id, cuit, cust, date))
            orders.append(id)
        
            inCatalog = [p for (c,p) in catalog.keys() if c == cuit] # we get the product for the given company
            if not inCatalog: continue # If there is no catalog for the given company, we go on
            
            nItems = min(len(inCatalog), random.randint(1,6)) # We get 1 or 6 different products, or less if the company has lesser catalog
            order_total = 0

            items = random.sample(inCatalog, k=nItems)

            for it in items:
                lineid = fake.unique.numerify(text="###########")
                quantity = max(1, min(8, np.random.poisson(lam = 3.0))) # this generates a quantity between 1 and 8 of poisson dist with lambda = 3
                price = catalog[(cuit, it)]
                cur.execute("""INSERT INTO order_items (id, order_id, product_id, quantity, price) 
                               VALUES (%s, %s, %s, %s, %s)""", (lineid, id, it, quantity, price))
                order_total += (quantity * price)

            order_total *= 1.05 # Lets fake a 5% increase for delivery and transport cost
            cur.execute("UPDATE orders SET total_cost = %s WHERE id = %s", (order_total, id))

        print("Created orders and order items")

        conn.commit()
        print("--- All data has been generated successfully ---")
        cur.close()
        conn.close()
        return names, companies

    except Exception as e:
        print(f"Error while loading data to the B2B Database: {e}")

if __name__ == "__main__":
    genB2BData()
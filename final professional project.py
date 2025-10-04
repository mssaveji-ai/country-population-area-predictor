import requests
from bs4 import BeautifulSoup
import sqlite3
import numpy as np
from sklearn.linear_model import LinearRegression

def fetch_countries():
    soup = BeautifulSoup(requests.get("https://www.scrapethissite.com/pages/simple/").text,"html.parser")
    return [(c.select_one(".country-name").text.strip(),
        c.select_one(".country-capital").text.strip(),
        int(c.select_one(".country-population").text.strip()),
        float(c.select_one(".country-area").text.strip()))
        for c in soup.select(".country")]
def save_to_database(data):
    with sqlite3.connect("countries3.db") as conn:
        cur = conn.cursor() 
        cur.execute("""create table if not exists countries3
                    (name text primary key, capital text, population integer, area real, predicted_area real)             """)
        for d in data:
            cur.execute("insert or ignore into countries3 (name,capital,population,area) values(?,?,?,?)", d)
        conn.commit()
def get_data():
    with sqlite3.connect("countries3.db") as conn:
        return conn.execute("select name, population, area from countries3").fetchall()
def predict_data():
    data = get_data()
    names,x,y = [d[0] for d in data],np.array([d[1] for d in data]).reshape(-1,1),np.array([d[2] for d in data])
    model = LinearRegression().fit(x,y)
    return names, model.predict(x)
def save_predictions(names, predicted_areas):
    with sqlite3.connect("countries3.db") as conn:
        cursor = conn.cursor()
        for name, area in zip(names, predicted_areas):
            cursor.execute("Update countries3 SET predicted_area = ? WHERE name = ? ",(area,name))
        conn.commit()
save_to_database(fetch_countries())
names, predicted_areas = predict_data()
save_predictions(names, predicted_areas)

with sqlite3.connect("countries3.db") as conn:
    for row in conn.execute("select * from countries3"):
        print(row)

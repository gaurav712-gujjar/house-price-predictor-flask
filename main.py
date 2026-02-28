import numpy as np 
import pandas as pd 
import pymysql

conn = pymysql.connect(

        host     = 'localhost',
        user     = 'root',
        password = '----',
        database = 'house'
)

query = 'select * from price'

df = pd.read_sql(query, conn)
# print(df)

conn.close()
cat = df.select_dtypes(include=['object']).columns
# print(cat)


x = df.drop(columns=['Price'])
y = df['Price']

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib


preprocess = ColumnTransformer(transformers=[

    ("encoding", OneHotEncoder(handle_unknown='ignore'),cat)
], remainder='passthrough')


model = Pipeline( steps=[

    ("encoding", preprocess),
    ("regraction", LinearRegression())
])



# train test split 
x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)


# Apply Model 
model.fit(x_train, y_train)

# Test Model
y_pred = model.predict(x_test)
score = model.score(x_test, y_test)
print(f"R² Score : {score:.2f}")
print(f"MAE      : ₹{mean_absolute_error(y_test, y_pred):,.0f}")
print(f"RMSE     : ₹{mean_squared_error(y_test, y_pred)**.5:,.0f}")


# Save model 
joblib.dump(model, "house.pkl")
print("model save")

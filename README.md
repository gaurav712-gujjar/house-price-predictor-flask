# 🏡 HomeVal — House Price Predictor

A full-stack web application built with **Flask** and **Machine Learning** that predicts residential property prices in Indian Rupees (₹). Features user authentication, login activity logging, a contact form, and a premium dark-themed UI with animations.

---

## ✨ Features

- 🔮 **ML Price Prediction** — Linear Regression model predicts house prices based on 9 property parameters
- 🔐 **User Authentication** — Register, login, and logout with hashed passwords
- 🗂️ **Login Activity Logs** — Every login attempt (success or failed) is recorded with IP address and timestamp
- 📬 **Contact Form** — Users can send messages which are saved to the database
- 💅 **Premium Dark UI** — Animated, responsive interface with gold accents
- 💾 **MySQL Integration** — All data (predictions, users, login logs, contact messages) saved to database

---

## 🖥️ Screenshots

| Page | Description |
|------|-------------|
| `/register` | Create a new account |
| `/login` | Sign in to access the app |
| `/` | Property details form |
| `/predict` | Predicted price result |
| `/contact` | Contact us form |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask |
| ML Model | Scikit-learn (Linear Regression), Joblib |
| Database | MySQL (via PyMySQL) |
| Frontend | HTML5, CSS3, Vanilla JS |
| Fonts | Playfair Display, Outfit (Google Fonts) |
| Auth | Werkzeug password hashing, Flask sessions |

---

## 📁 Project Structure

```
house-price-predictor/
│
├── app.py                  # Main Flask application
├── house.pkl               # Trained Linear Regression model
├── schema_update.sql       # SQL to create all required tables
├── README.md               # This file
│
└── templates/
    ├── index.html          # Property input form
    ├── result.html         # Prediction result page
    ├── register.html       # User registration page
    ├── login.html          # User login page
    └── contact.html        # Contact us page
```

---

## 🗄️ Database Schema

Run `schema_update.sql` once to create all required tables in your MySQL `house` database.

### `users` — Stores registered accounts
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK) | Auto-increment |
| `name` | VARCHAR(100) | Full name |
| `email` | VARCHAR(150) | Unique email address |
| `password` | VARCHAR(255) | Bcrypt-hashed password |
| `created_at` | TIMESTAMP | Registration time |

### `login_logs` — Records every login attempt
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK) | Auto-increment |
| `user_id` | INT (FK) | Links to `users.id` (NULL if email not found) |
| `email` | VARCHAR(150) | Email used in attempt |
| `status` | ENUM | `success` or `failed` |
| `ip_address` | VARCHAR(45) | User's IP (supports IPv4 & IPv6) |
| `login_time` | DATETIME | Exact timestamp |

### `details` — Stores each prediction
| Column | Type | Description |
|--------|------|-------------|
| `Location` | VARCHAR | Urban / Suburban / Rural |
| `Condition` | VARCHAR | Poor / Fair / Good / Excellent |
| `Area` | INT | Square footage |
| `Bedrooms` | INT | Number of bedrooms |
| `Bathrooms` | INT | Number of bathrooms |
| `Floors` | INT | Number of floors |
| `Age` | INT | Property age in years |
| `Garage` | INT | Number of garage spaces |
| `Pool` | INT | 0 = No, 1 = Yes |
| `Predicted_Price` | FLOAT | Price in INR |

### `contact_messages` — Stores contact form submissions
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK) | Auto-increment |
| `name` | VARCHAR(100) | Sender's name |
| `email` | VARCHAR(150) | Sender's email |
| `subject` | VARCHAR(255) | Message subject |
| `message` | TEXT | Full message body |
| `created_at` | TIMESTAMP | Submission time |

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/homeval.git
cd homeval
```

### 2. Install Python dependencies
```bash
pip install flask pymysql pandas joblib scikit-learn werkzeug
```

### 3. Set up MySQL database
```bash
# Log in to MySQL
mysql -u root -p

# Create the database
CREATE DATABASE house;

# Exit and run the schema
mysql -u root -p house < schema_update.sql
```

### 4. Add your trained model
Place your trained model file as `house.pkl` in the root directory.  
The model must accept a DataFrame with these columns:
```
Location, Condition, Area, Bedrooms, Bathrooms, Floors, Age, Garage, Pool
```

### 5. Configure database credentials
In `app.py`, update the `get_connection()` function:
```python
def get_connection():
    return pymysql.connect(
        host     = 'localhost',
        user     = 'root',
        password = 'YOUR_PASSWORD',   # ← change this
        database = 'house'
    )
```

### 6. Set a secret key
In `app.py`, change the secret key:
```python
app.secret_key = "your_very_secret_key_here"   # ← change this
```

### 7. Run the application
```bash
python app.py
```

Visit **http://127.0.0.1:5000** in your browser.

---

## 🔑 Model Input Parameters

| Parameter | Type | Options / Range |
|-----------|------|-----------------|
| `Location` | Categorical | Urban, Suburban, Rural |
| `Condition` | Categorical | Poor, Fair, Good, Excellent |
| `Area` | Integer | 300 – 6,000 sq ft |
| `Bedrooms` | Integer | 1 – 5 |
| `Bathrooms` | Integer | 1 – 4 |
| `Floors` | Integer | 1 – 3 |
| `Age` | Integer | 0 – 100 years |
| `Garage` | Integer | 0, 1, or 2 cars |
| `Pool` | Binary | 0 = No, 1 = Yes |

> **Currency:** Model output is in USD, converted to INR at **1 USD = ₹83.5**

---

## 🔐 Authentication Flow

```
/register  →  Saves name, email, hashed password to users table
/login     →  Verifies password, creates session, logs attempt to login_logs
/logout    →  Clears session
/ (index)  →  Protected by @login_required decorator
/predict   →  Protected by @login_required decorator
/contact   →  Public (no login required)
```

---

## 📊 Useful MySQL Queries

```sql
-- View all registered users
SELECT id, name, email, created_at FROM house.users;

-- View all login activity
SELECT * FROM house.login_logs ORDER BY login_time DESC;

-- View failed login attempts
SELECT * FROM house.login_logs WHERE status = 'failed';

-- View all predictions
SELECT * FROM house.details ORDER BY id DESC;

-- View all contact messages
SELECT * FROM house.contact_messages ORDER BY created_at DESC;
```

---

## 🚀 Future Improvements

- [ ] Admin dashboard to view all predictions and users
- [ ] Password reset via email
- [ ] Export predictions as PDF/CSV
- [ ] More ML models (Random Forest, XGBoost) with comparison
- [ ] Charts showing price trends by location and condition
- [ ] Deploy to cloud (Render / Railway / AWS)

---

## ⚠️ Disclaimer

This application is built **for educational purposes only**. Predicted prices are estimates generated by a machine learning model and should not be used for actual real estate decisions.

---

## 📄 License

MIT License — free to use and modify.
from flask import Flask, render_template, request, redirect, session, url_for
import pickle
import numpy as np

app = Flask(__name__)
app.secret_key = "secretkey123"  # Required for session

# Dummy login credentials
USERNAME = "admin"
PASSWORD = "9540"

# Load trained model
model = pickle.load(open('model.pkl', 'rb'))

# ---------------- LOGIN PAGE ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == USERNAME and password == PASSWORD:
            session['user'] = username
            return redirect(url_for('home'))
        else:
            return render_template('login.htm', error="Invalid Username or Password")

    return render_template('login.htm')


# ---------------- HOME / INDEX ----------------
@app.route('/home')
def home():
    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('index.htm')


# ---------------- PREDICTION ----------------
@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))

    age = int(request.form['age'])
    bmi = float(request.form['bmi'])
    children = int(request.form['children'])

    sex = request.form['sex']
    smoker = request.form['smoker']
    region = request.form['region']

    sex_male = 1 if sex == 'male' else 0
    smoker_yes = 1 if smoker == 'yes' else 0

    region_northwest = 1 if region == 'northwest' else 0
    region_southeast = 1 if region == 'southeast' else 0
    region_southwest = 1 if region == 'southwest' else 0

    final_input = np.array([[
        age,
        bmi,
        children,
        sex_male,
        smoker_yes,
        region_northwest,
        region_southeast,
        region_southwest
    ]])

    prediction = model.predict(final_input)
    output = "{:,.2f}".format(prediction[0])

    return render_template(
        'index.htm',
        prediction_text=f"Estimated Insurance Cost: ₹ {output}"
    )


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))


if __name__ == "__main__":
    app.run()
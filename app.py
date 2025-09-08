from flask import Flask, render_template,url_for,redirect,request, session 
import pyrebase
import requests



#
WEATHER_API_KEY = "d7a57a936d544baa8a9181500250809"
WEATHER_API_URL = "https://api.weatherapi.com/v1/current.json"
#firebase setup
Config = {
  "apiKey": "AIzaSyCFSCNVBAx5rjXFiCRYqdv5L8HJlwzJnDA",
  "authDomain": "meet-task.firebaseapp.com",
  "databaseURL": "https://meet-task-default-rtdb.europe-west1.firebasedatabase.app",
  "projectId": "meet-task",
  "storageBucket": "meet-task.firebasestorage.app",
  "messagingSenderId": "711622878405",
  "appId": "1:711622878405:web:780fe7ca501ea7fdf37cac",
  "measurementId": "G-L6803LSKLX"
}
firebase = pyrebase.initialize_app(Config)
auth = firebase.auth()
db = firebase.database()
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = "Amir"

#project
@app.route('/sign-up', methods = ['GET', 'POST'])
def signUp():
  if request.method == 'POST':
    email = request.form['email']
    password = request.form['password']
    username = request.form['username']
    try:
      user = {'email' : email, 'username': username, 'conversation': {}}
      session['user'] = auth.create_user_with_email_and_password(email, password)
      db.child('Users').child(session['user']['localId']).set(user)
      return redirect(url_for('weather'))
    except:
      return redirect(url_for("error"))
  return render_template("signUp.html")

@app.route('/sign-in', methods=['GET','POST'])
def signIn():
  if request.method == 'POST':
    email = request.form['email']
    password = request.form['password']
    try:
      session['user'] = auth.sign_in_with_email_and_password(email, password)
      return redirect(url_for('weather'))
    except:
      return redirect(url_for("error"))
  return render_template("signIn.html")

@app.route('/sign-out')
def signOut():
  if 'user' in session:
    del session['user']
  return redirect(url_for('signIn'))
@app.route('/error')
def error():
  return render_template("error.html")
@app.route('/', methods=['GET','POST'])
def weather():
  if 'user' not in session:
    return redirect(url_for('signIn'))
  weather_data = None
  error = None
  success = None
  location = 'Israel'
  try:
    params = {
      'key': WEATHER_API_KEY,
      'q': location,
      'aqi': 'no'
    }
    response = requests.get(WEATHER_API_URL, params=params)
    response.raise_for_status()
    weather_data = response.json()
  except:
    error = "Error fetching weather data"
  if request.method == 'POST':
    feedback = request.form['feedback']
    if feedback:
      try:
        db.child('Users').child(session['user']['localId']).child('feedback').push(feedback)
        success = "Thank you for your feedback!"  
      except Exception as e:
        error = f"Error saving feedback{e}"

  
  return render_template('weather.html', weather=weather_data, error=error, success=success)
if __name__ == '__main__':
    app.run()
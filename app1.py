from flask import Flask,flash,render_template,send_file,request,redirect,url_for,session,flash,abort,jsonify
from flask_session import Session
from flask_mysqldb import MySQL
from otp import genotp
from datetime import date
from datetime import datetime
from cmail import sendmail
from itsdangerous import URLSafeTimedSerializer
from key import secret_key,salt1,salt2
from tokenreset import token
import io
from io import BytesIO
from pywttr import Wttr
import random
app=Flask(__name__)
app.secret_key=secret_key
app.config['SESSION_TYPE']='filesystem'
app.config['MYSQL_HOST']='localhost'
app.config['MYSQL_USER']='root'
app.config['MYSQL_PASSWORD']='admin'
app.config['MYSQL_DB']='weather'
Session(app)
mysql=MySQL(app)
import re



@app.route('/')
def index():
    return render_template('home.html')

@app.route('/registration', methods = ['GET','POST'])
def register():
    if request.method=='POST':
        email=request.form['email']
        password=request.form['password']
        cursor=mysql.connection.cursor()
        cursor.execute ('select email from signup')
        edata = cursor.fetchall()
       
        if (email,)in edata:
            flash('email already exits')                                                                                                                                                                                                                                                                                                                                                                                                                                                         
            return render_template('signup.html')
        cursor.close()
        data={'email':email,'password':password}
        subject='Email Confirmation'
        body=f"Thanks for signing up\n\nfollow this link for further steps-{url_for('confirm',token=token(data,salt1),_external=True)}"
        sendmail(to=email,subject=subject,body=body)
        flash('confirmation link sent to mail')
        return redirect(url_for('login'))
    return render_template('signup.html')
@app.route('/confirm/<token>')
def confirm(token):
    try:
        serializer=URLSafeTimedSerializer(secret_key)
        data=serializer.loads(token,salt=salt1,max_age=300)
    except Exception as e:
        return 'Link Expired register again'
    else:
        cursor=mysql.connection.cursor()
        username=data['email']
        cursor.execute('select count(*) from signup where email=%s',[username])
        count=cursor.fetchone()[0]
        if count==1:
            cursor.close()
            flash('You are already registerterd!')
            return redirect(url_for('login'))
        else:
            cursor.execute('insert into signup (email,password) values(%s,%s)',[data['email'],data['password']])
            mysql.connection.commit()
            cursor.close()
            flash('Details registered!')
            return redirect(url_for('login'))
@app.route('/login',methods =['GET','POST'])
def login():
    if session.get('user'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        email=request.form['email']
        password=request.form['password']
        cursor = mysql.connection.cursor()
        cursor.execute('select count(*) from signup where email=%s and password=%s',[email,password])#if the count is 0 then either username or password is wrong or if it is 1 then it is login successfully
        count = cursor.fetchone()[0]
        if count == 0:
            flash('Invalid username or password')
            return render_template('login.html')
        else:
            session['user'] = email
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/weather app')
def home():
    if session.get('user'):
        return render_template('weather.html')
    else:
        flash('LOGIN FIRST')
        return redirect(url_for('login'))
@app.route('/logout')
def logout():
    if session.get('user'):
        session.pop('user')
        return redirect(url_for('index'))
    else:
        flash('ALREADY YOU LOGGED OUT')
        return redirect(url_for('login'))

@app.route('/forgetpassword',methods=['GET','POST'])
def forgot():
    if request.method=='POST':
        id1=request.form['email']
        cursor=mysql.connection.cursor()
        cursor.execute('select count(*) from signup where email=%s',[id1])
        count=cursor.fetchone()[0]
        cursor.close()
        if count==1:
            cursor=mysql.connection.cursor()

            cursor.execute('SELECT email from signup where email=%s',[id1])
            email=cursor.fetchone()[0]
            cursor.close()
            subject='Forget Password'
            confirm_link=url_for('reset',token=token(id1,salt=salt2),_external=True)
            body=f"Use this link to reset your password-\n\n{confirm_link}"
            sendmail(to=email,body=body,subject=subject)
            flash('Reset link sent check your email')
            return redirect(url_for('login'))
        else:
            flash('Invalid email id')
            return render_template('forgot1.html')
    return render_template('forgot1.html')


@app.route('/reset/<token>',methods=['GET','POST'])
def reset(token):
    try:
        serializer=URLSafeTimedSerializer(secret_key)
        id1=serializer.loads(token,salt=salt2,max_age=180)
    except:
        abort(404,'Link Expired')
    else:
        if request.method=='POST':
            newpassword=request.form['npassword']
            confirmpassword=request.form['cpassword']
            if newpassword==confirmpassword:
                cursor=mysql.connection.cursor()
                cursor.execute('update  signup set password=%s where email=%s',[newpassword,id1])
                mysql.connection.commit()
                flash('Reset Successful')
                return redirect(url_for('login'))
            else:
                flash('Passwords mismatched')
                return render_template('newpassword.html')
        return render_template('newpassword.html')



'''@app.route('/forecast',methods=['GET','POST'])
def forecast():
    place='vijayawada'
    wttr=Wttr(place)
    forecast=wttr.en()
    data=forecast.weather
    day1=data[0]
    day2=data[1]
    day3=data[2]

    sunset=day1.astronomy[0].sunset
    sunrise=day1.astronomy[0].sunrise
    temperature=day1.avgtemp_c
    humidity=day1.hourly[0].humidity
    pressure=day1.hourly[0].pressure

    if request.method=='POST':
        place=request.form['city']
        def normalize_city_name(place):
            # Keep only alphabets and convert to lowercase
            return re.sub('[^a-z]', '', city.lower())
        city_table = normalize_city_name(place)

        # Check if table exists
        cursor.execute("SHOW TABLES LIKE %s", (city_table,))
        exists = cursor.fetchone()

        # Create table if it doesn't exist
        if not exists:
            cursor.execute(f"""
            CREATE TABLE {city_table} (
            date VARCHAR(10) PRIMARY KEY,
            sunrise VARCHAR(10),
            sunset VARCHAR(10),
            temperature VARCHAR(10),
            humidity VARCHAR(10),
            pressure VARCHAR(10))""")
            mysql.connection.commit()

        wttr=Wttr(city_table)
        forecast=wttr.en()
        data=forecast.weather
        day1=data[0]
        day2=data[1]
        day3=data[2]
        year=date.today().year
        month=date.today().month
        day=date.today().day
        date_today=datetime.strftime(date.today(),'%Y%m%d')
        sunset=day1.astronomy[0].sunset
        sunrise=day1.astronomy[0].sunrise
        temperature=day1.avgtemp_c
        humidity=day1.hourly[0].humidity
        pressure=day1.hourly[0].pressure
        if exists:
            cursor=mysql.connection.cursor()
            print(datetime.now().date())
            cursor.execute('select count(*) from %s where date=%s'%(city_table,date_today))
            data=cursor.fetchone()
            print(data)
            if data[0]==0:
                query=f'insert into {city_table} values(%s,%s,%s,%s,%s,%s)'
                cursor.execute(query,(date_today,sunrise,sunset,temperature,humidity,pressure))
                mysql.connection.commit()
    return render_template('forecast.html',day1=day1,day2=day2,day3=day3)'''

import requests

@app.route('/forecast', methods=['GET', 'POST'])
def forecast():
    place = 'vijayawada'  # Default city
    if request.method == 'POST':
        place = request.form['city']

    url = f"https://wttr.in/{place}?format=j1"

    try:
        response = requests.get(url)
        data = response.json()

        day1 = data['weather'][0]
        day2 = data['weather'][1]
        day3 = data['weather'][2]

        sunrise = day1['astronomy'][0]['sunrise']
        sunset = day1['astronomy'][0]['sunset']
        temperature = day1['avgtempC']
        humidity = day1['hourly'][0]['humidity']
        pressure = day1['hourly'][0]['pressure']

        return render_template(
            'forecast.html',
            day1=day1, day2=day2, day3=day3,
            sunrise=sunrise, sunset=sunset,
            temperature=temperature, humidity=humidity, pressure=pressure,
            place=place
        )

    except Exception as e:
        return f"Error fetching weather data: {e}"

@app.route('/save_weather', methods=['POST'])
def save_weather():
    data = request.get_json()
    city = data['city']
    
    def normalize_city_name(city):
        return re.sub('[^a-z]', '', city.lower())

    city_table = normalize_city_name(city)

    cursor = mysql.connection.cursor()
    cursor.execute("SHOW TABLES LIKE %s", (city_table,))
    exists = cursor.fetchone()

    if not exists:
        cursor.execute(f"""
            CREATE TABLE {city_table} (
            date VARCHAR(10) PRIMARY KEY,
            sunrise VARCHAR(10),
            sunset VARCHAR(10),
            temperature VARCHAR(10),
            humidity VARCHAR(10),
            pressure VARCHAR(10))""")
        mysql.connection.commit()

    date_today = data['date']
    cursor.execute(f"SELECT COUNT(*) FROM {city_table} WHERE date = %s", (date_today,))
    entry = cursor.fetchone()

    if entry[0] == 0:
        cursor.execute(f"""INSERT INTO {city_table} (date, sunrise, sunset, temperature, humidity, pressure)
                           VALUES (%s, %s, %s, %s, %s, %s)""",
                       (data['date'], data['sunrise'], data['sunset'],
                        data['temperature'], data['humidity'], data['pressure']))
        mysql.connection.commit()

    return jsonify({'status': 'success'})

@app.route('/previous1')
def previous1():
    return render_template('drop down.html')
@app.route('/view/<city>',methods=['GET','POST'])
def view_city(city):
    cursor=mysql.connection.cursor()
    cursor.execute(f"select * from {city}")
    data=cursor.fetchall()
    return render_template('previous weather.html',data=data)
app.run(use_reloader=True,debug=True)


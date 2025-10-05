import os
from flask import Flask, render_template,request,redirect,url_for,session
import pandas as pd
from hfacs_master import master
from creds import credentials
import json
import datetime
from data import update_json

base_dir = os.path.dirname(os.path.abspath(__file__))
app=Flask(__name__)
app.secret_key = 'john_the_don'


@app.route('/login', methods=['GET','POST'])

def login():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']

        #Read JSON
        with open("./data/users.json") as f:
            users_data=json.load(f)
        
        if username in users_data and users_data[username]["password"]==password:
            session['username']=username
            return redirect(url_for('index'))
        else:
            return "Invalid Credentials"
    
    return render_template('login.html')




@app.route('/', methods=['GET','POST'])
def index():
    
    if 'username' not in session:
        return render_template('login.html')
    
    username=session['username']
    
    with open("./data/users.json") as f:
            users_data=json.load(f)

    current_user=users_data[username]
    
    total_done=sum(len(users['reports']) for users in users_data.values())
    
    return render_template('index.html',
                           data=users_data,
                           total=total_done,
                           user=current_user)


@app.route('/details', methods=['GET', 'POST'])

def details():
    
    if request.method=='POST':
        continent=request.form['continent']
        date=request.form['date']
        operator=request.form['operator']
        flight_number=request.form['flight_number']
        
        with open('./data/users.json') as f:
            users_data=json.load(f)

        for x in users_data:
            if flight_number in users_data[x]['reports']:
                return f"Report Already Studied by {x}"
        
        session['flight_details']= {
                'Flight Number': flight_number,
                'Operator': operator,
                'Date': date,
                'Continent': continent
        }

        
        
        return redirect(url_for('classification'))
        
    return render_template('details.html') 

@app.route('/classification', methods=['GET', 'POST'])
    
def classification():    
    
    
    return render_template('classification.html', HFACS=master.HFACS_MASTER, flight_data=session)


@app.route('/confirmation', methods=['GET', 'POST'])
def confirmation():
    nodes=[]
    code_vector=[]
    with open('./data/users.json') as f:
            users_data=json.load(f)
    
    
    for level1,subcats in master.HFACS_MASTER.items():
        if isinstance(subcats,dict):
            for level2,further in subcats.items():
                if isinstance(further,dict):
                    for level3,details in further.items():
                        if isinstance(details,dict):
                            for detail,code in details.items():
                                checked=request.form.get(detail)
                                if checked:
                                    code_vector.append(checked)
                                    nodes.append(detail)
                            
                        else:
                            checked=request.form.get(level3)
                            if checked:
                                code_vector.append(checked)
                                nodes.append(level3)

    session['code_vector']=code_vector
    session['nodes']=nodes
    
    return render_template('confirmation.html',selected=nodes,flight_data=session,data=users_data[session['username']])


@app.route('/logout', methods=['GET','POST'])
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/post_submission', methods=['GET','POST'])
def post_submission():
    update_json.update_reports_json(session,base_dir)
    return redirect(url_for('index'))

if __name__=="__main__":
    app.run(debug=True)


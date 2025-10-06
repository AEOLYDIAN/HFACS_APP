import os
from flask import Flask, render_template,request,redirect,url_for,session
from hfacs_master import master
from creds import credentials
from data import str_to_edges
from pymongo import MongoClient

base_dir = os.path.dirname(os.path.abspath(__file__))
app=Flask(__name__)
app.secret_key = 'john_the_don'

MONGO_URI="mongodb+srv://aditya:MacBook12345@hfacsapp.rn0p4vk.mongodb.net/"

client = MongoClient(MONGO_URI)
db = client['HFACS_App']
users_col = db['Users']
reports_col=db['Report_Records']

try:
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)




@app.route('/login', methods=['GET','POST'])

def login():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']

        user=users_col.find_one({"username":username})
        print(user)

        if user and user.get("password")==password:
            
                session['username']=username
                return redirect(url_for('index'))
            
        else:
            return "INVALID CREDS"
        

    




@app.route('/', methods=['GET','POST'])
def index():
    
    if 'username' not in session:
         return render_template('login.html')
    
    current_user=users_col.find_one({"username":session['username']})
    user_done=len(current_user.get('reports'))
    all_users = users_col.find()
    total_done=sum(len(u.get('reports')) for u in all_users)

    
   
    
   

    return render_template('index.html',
                           data=current_user,
                           total=total_done,
                           user=user_done)

    

@app.route('/details', methods=['GET', 'POST'])

def details():
    
    if request.method=='POST':
        continent=request.form['continent']
        date=request.form['date']
        operator=request.form['operator']
        flight_number=request.form['flight_number']
        link=request.form['link']
        
        if not flight_number:
            return "Must include flight number"

        if reports_col.find_one({"Flight Details.Flight Number":flight_number}):
            return "Report Already Submitted"
        
        
        
        session['flight_details']= {
                'Flight Number': flight_number,
                'Operator': operator,
                'Date': date,
                'Continent': continent,
                'Link':link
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
    
    return render_template('confirmation.html',selected=nodes,flight_data=session,codes=code_vector)

@app.route('/post_submission', methods=['GET','POST'])
def post_submission():
    
    if request.method=="POST":
        edges_raw = request.form.get('edges_ko_raw_string', '').strip()

        
        edges_list = str_to_edges.parse_edges(edges_raw)
        
        session['edges']=edges_list  
        details=session['flight_details']

        json_string={'Flight Details':{
        'Flight Number': details['Flight Number'],
        'Operator':details['Operator'],
        'Date':details['Date'],
        'Continent':details['Continent'],
        'Link':details['Link']
        },
        'Report Studied by': session["username"],
        'Code Vector':session['code_vector'],
        'Edges':session['edges'],
        'Nodes':session['nodes']
        }

        reports_col.insert_one(json_string)
        users_col.update_one(
        {"username": session["username"]},  # Filter
        {"$push": {"reports": details['Flight Number']}}  # Push into list
        )
        
        return render_template('success.html')
    
    return redirect(url_for('index'))



@app.route('/logout', methods=['GET','POST'])
def logout():
    session.clear()
    return redirect(url_for('index'))


if __name__=="__main__":
    app.run(debug=True)


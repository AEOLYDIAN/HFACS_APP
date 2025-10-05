import json
import os

def update_reports_json(session_data,base_dir):
    this_dir=os.path.dirname(os.path.abspath(__file__))
    users_path = os.path.join(base_dir,this_dir, 'users.json')
    report_path = os.path.join(base_dir,this_dir, 'report.json')
    
    details=session_data['flight_details']
    with open(users_path) as f:
            users_data=json.load(f)
    
            users_data[session_data['username']]['reports'].append(details['Flight Number'])
    
    
    json_string={'Flight Details':{
        'Flight Number': details['Flight Number'],
        'Operator':details['Operator'],
        'Date':details['Date'],
        'Continent':details['Continent']
        },
        'Report Studied by': users_data[session_data['username']]['first_name'],
        'Code Vector':session_data['code_vector'],
        'Nodes':session_data['nodes']
        }
    
    with open(report_path, 'r') as r:
        data=json.load(r)
        data.append(json_string)

    with open(report_path,'w') as r:
        json.dump(data,r,indent=2)


    

    with open(users_path,'w') as f:
        json.dump(users_data,f,indent=2)

     

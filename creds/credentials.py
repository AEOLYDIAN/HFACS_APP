import json

class Users:
    def __init__(self, username, password, first_name="", last_name="", progress=None):
        self.username=username
        self.password=password
        self.first_name = first_name
        self.last_name = last_name
        self.name = first_name + " " + last_name
        self.list_of_reports=progress or []

    def password_validate(self,password_input):
        return self.password==password_input
    
    def add_report(self,report):
        self.list_of_reports.append(report)
    
    def to_dict(self):
        return {
            'password':self.password,
            'Name':self.name,
            'Reports_done':self.list_of_reports
        }
    
    def save(self,users_dict, filename="..data/users.json"):
        users_dict[self.username]=self
            
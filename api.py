from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
api = Api(app)

class MouseModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mouse_name = db.Column(db.String(80), unique=True, nullable=False)
    weight = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f"Mouse(mouse_name = {self.mouse_name}, weight = {self.weight})"
    
mouse_args = reqparse.RequestParser()
mouse_args.add_argument("mouse_name", type=str, required=True, help="Mouse name cannot be blank")
mouse_args.add_argument("weight", type=str, required=True, help="Weight cannot be blank")

mouseFields = {
    "id": fields.Integer,
    "mouse_name": fields.String,
    "weight": fields.String
    }

class Mice(Resource):
    @marshal_with(mouseFields)
    def get(self):
        mice = MouseModel.query.all()
        return mice 
    
    @marshal_with(mouseFields)
    def post(self):
        args = mouse_args.parse_args()
        mouse = MouseModel(mouse_name=args["mouse_name"], weight=args["weight"])
        db.session.add(mouse)
        db.session.commit()
        mice = MouseModel.query.all()
        return mouse, 201
    
class Mouse(Resource):
    @marshal_with(mouseFields)
    def get(self, id):
        mouse = MouseModel.query.filter_by(id=id).first()
        if not mouse:
            abort(404, "Mouse not found")
        return mouse
    
    @marshal_with(mouseFields)
    def patch(self, id):
        args = mouse_args.parse_args()
        mouse = MouseModel.query.filter_by(id=id).first()
        if not mouse:
            abort(404, "Mouse not found")
        mouse.mouse_name = args["mouse_name"]   
        mouse.weight = args["weight"]
        db.session.commit()
        return mouse
    
    @marshal_with(mouseFields)
    def delete(self, id):
        mouse = MouseModel.query.filter_by(id=id).first()
        if not mouse:
            abort(404, message="Mouse not found")
        
        db.session.delete(mouse)
        db.session.commit()
        return '', 204
    
    # this is the format in the url section
api.add_resource(Mice, "/api/mice")
api.add_resource(Mouse, "/api/mice/<int:id>")

@app.route("/")
def home():
    return '<h1>Flask REST API</h1>'

if __name__ == "__main__":
    app.run(debug=True)

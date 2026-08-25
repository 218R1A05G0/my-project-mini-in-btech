
from flask import Flask, render_template, flash, redirect, jsonify,request, session, logging, url_for,Response,send_from_directory
from werkzeug.utils import secure_filename
from flask_sqlalchemy import SQLAlchemy
from forms import LoginForm, RegisterForm,AdminLoginForm,AddBrandForm
from werkzeug.security import generate_password_hash, check_password_hash
import pickle
import numpy as np
from PIL import Image
from tensorflow.keras.models import load_model



app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'

app.config['SECRET_KEY'] = '!9m@S-dThyIlW[pHQbN^'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:@localhost/kitsw'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

db = SQLAlchemy(app)


class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name= db.Column(db.String(15), unique=True)

    username = db.Column(db.String(15), unique=True)

    email = db.Column(db.String(50), unique=True)

    password = db.Column(db.String(256), unique=True)


def predict(values, dic):
    if len(values) == 8:
        try:
            model = pickle.load(open('models/diabetes-prediction-rfc-model.pkl','rb'))
            values = np.asarray(values)
            return model.predict(values.reshape(1, -1))[0]
        except Exception as e:
            print(e)        
    elif len(values) == 9:
        try:    
            model = pickle.load(open('models/Breast.pkl','rb'))
            values = np.asarray(values)
            return model.predict(values.reshape(1, -1))[0]
        except Exception as e:
            print(e)
    elif len(values) == 13:
        try:
            model = pickle.load(open('models/heart.pkl','rb'))
            values = np.asarray(values)
            return model.predict(values.reshape(1, -1))[0]
        except Exception as e:
            print(e)
    elif len(values) == 18:
        try:
            model = pickle.load(open('models/kidney.pkl','rb'))
            values = np.asarray(values)
            return model.predict(values.reshape(1, -1))[0]
        except Exception as e:
            print(e)
    elif len(values) == 10:
        try:
            model = pickle.load(open('models/liver.pkl','rb'))
            values = np.asarray(values)
            return model.predict(values.reshape(1, -1))[0]
        except Exception as e:
            print(e)

@app.route("/")
def home():
    return render_template('home.html')

@app.route("/uhome")
def uhome():
    return render_template('home1.html')


@app.route("/diabetes", methods=['GET', 'POST'])
def diabetesPage():
    return render_template('diabetes.html')

@app.route("/cancer", methods=['GET', 'POST'])
def cancerPage():
    return render_template('breast_cancer.html')

@app.route("/heart", methods=['GET', 'POST'])
def heartPage():
    return render_template('heart.html')

@app.route("/kidney", methods=['GET', 'POST'])
def kidneyPage():
    return render_template('kidney.html')

@app.route("/liver", methods=['GET', 'POST'])
def liverPage():
    return render_template('liver.html')

@app.route("/malaria", methods=['GET', 'POST'])
def malariaPage():
    return render_template('malaria.html')

@app.route("/pneumonia", methods=['GET', 'POST'])
def pneumoniaPage():
    return render_template('pneumonia.html')

@app.route("/predict", methods = ['POST', 'GET'])
def predictPage():
    try:
        if request.method == 'POST':
            to_predict_dict = request.form.to_dict()
            diseaseName=to_predict_dict['disease']
            print("DISEASE : ",diseaseName)
            del to_predict_dict['disease']
            accur=""
            if diseaseName=="diabetes":
                accur=98.25
            elif diseaseName=="cancer":
                accur=98.10
            elif diseaseName=="heart":
                accur=85.25
            elif diseaseName=="kidney":
                accur=99.0
            elif diseaseName=="liver":
                accur=78.0

            print("VALUES : ",to_predict_dict)
            to_predict_list = list(map(float, list(to_predict_dict.values())))
            print("LIST : ",to_predict_list)
            pred = predict(to_predict_list, to_predict_dict)
            print(type(pred))
            
            
    except:
        message = "Please enter valid Data"
        return render_template("home.html", message = message)

    return render_template('predict.html', pred = pred,diseaseName=diseaseName,accuracy=accur)

@app.route("/malariapredict", methods = ['POST', 'GET'])
def malariapredictPage():
    if request.method == 'POST':
        try:
            if 'image' in request.files:
                img = Image.open(request.files['image'])
                img = img.resize((36,36))
                img = np.asarray(img)
                img = img.reshape((1,36,36,3))
                img = img.astype(np.float64)
                model = load_model("models/malaria.h5")
                pred = np.argmax(model.predict(img)[0])
        except:
            message = "Please upload an Image"
            return render_template('malaria.html', message = message)
    return render_template('malaria_predict.html', pred = pred)

@app.route("/pneumoniapredict", methods = ['POST', 'GET'])
def pneumoniapredictPage():
    if request.method == 'POST':
        try:
            if 'image' in request.files:
                img = Image.open(request.files['image']).convert('L')
                img = img.resize((36,36))
                img = np.asarray(img)
                img = img.reshape((1,36,36,1))
                img = img / 255.0
                model = load_model("models/pneumonia.h5")
                pred = np.argmax(model.predict(img)[0])
        except:
            message = "Please upload an Image"
            return render_template('pneumonia.html', message = message)
    return render_template('pneumonia_predict.html', pred = pred)




'''@app.route('/login/', methods = ['GET', 'POST'])
def login():

    form = LoginForm(request.form)

    if request.method == 'POST' and form.validate:

        user = User.query.filter_by(email = form.email.data).first()

        if user:

            if check_password_hash(user.password, form.password.data):

                flash('You have successfully logged in.', "success")
                
                session['logged_in'] = True

                session['email'] = user.email 

                session['username'] = user.username

                return redirect(url_for('uhome'))

            else:

                flash('Username or Password Incorrect', "Danger")

                return redirect(url_for('login'))

    return render_template('login.html', form = form)


@app.route('/register/', methods = ['GET', 'POST'])
def register():
    
    form = RegisterForm(request.form)
    
    if request.method == 'POST' and form.validate():
    
        hashed_password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
    
        new_user = User(
            
            name = form.name.data, 
            
            username = form.username.data, 
            
            email = form.email.data, 
            
            password = hashed_password)
    
        db.session.add(new_user)
    
        db.session.commit()
    
        flash('You have successfully registered', 'success')
    
        return redirect(url_for('login'))
    
    else:
    
        return render_template('register.html', form = form)

@app.route('/logout/')
def logout():
    
    session['logged_in'] = False

    return redirect(url_for('home'))
	



@app.route('/admin_login/',methods=['GET', 'POST'])
def admin_login():
    form = AdminLoginForm(request.form)
    if request.method == 'POST' and form.validate():
         username=request.form['username']
         password=request.form['password']
         if username=="admin@gmail.com" and password=="admin":
              session['logged_in'] = True
              session['username'] = username
              return redirect(url_for('ahome'))
         else:
             flash('Username or Password Incorrect', "Danger")
             return redirect(url_for('admin_login'))
    return render_template('admin.html',form=form)


@app.route('/ahome/')
def ahome():
    return render_template('adminHome.html')


	

@app.route('/viewBrand/')
def viewBrand():
    mobileList = db.session.query(User).all()
    myList=[]
    for mobile in mobileList:
        mob=list()
        print(mobile.name)
        print(mobile.username)
        print(mobile.email)
        myList.append(mob)
    return render_template('viewBrand.html',myList=mobileList)

@app.route('/delete/',methods=['GET','POST'])
def delete():
    id = request.args.get('id')
    m=db.session.query(User).get(id)
    db.session.delete(m)
    db.session.commit()

    print("ID : {}".format(id))
    return redirect(url_for('viewBrand'))'''



def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1] in ALLOWED_EXTENSIONS

if __name__ == '__main__':
	app.run(debug = True)
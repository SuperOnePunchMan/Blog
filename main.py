from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime 
from werkzeug.security import generate_password_hash, check_password_hash
from decouple import config
from flask_login import  LoginManager, current_user, login_required, login_user, logout_user, UserMixin
from flask_migrate import Migrate


app = Flask(__name__)
db = SQLAlchemy()
login_manager= LoginManager(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///blog.db"
app.secret_key= config("SECRET_KEY")
db.init_app(app)

class User(UserMixin,db.Model): 
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key = True)
    username= db.Column(db.String(), nullable = False,unique = True )
    email = db.Column(db.String(), nullable = False,unique = True)
    password = db.Column(db.String(), nullable = False)
    gender = db.Column(db.String(), nullable = False)


    def __str__ (self):
        return f"User {self.username}"


class Blog(db.Model):
    __tablename__ = "blog"
    id = db.Column(db.Integer, primary_key = True)
    title= db.Column(db.String(), nullable = False,unique = True )
    content = db.Column(db.Text(), nullable = False)
    created_at = db.Column(db.DateTime(), nullable = False,default = datetime.now)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable = False)
    author = db.relationship("User", backref = db.backref("blog"), lazy = True)

    def __str__(self):
        return f"Blog {self.title} by {self.author.username}"

with app.app_context():
    db.create_all()

@login_manager.user_loader
def user_loader(id):
    return db.session.get(User, int(id))

@app.route('/')
def base():
    #content = Blog.query.all()
    contents =Blog.query.order_by(Blog.created_at.desc()).all()

    return render_template("base.html",current_user=current_user, context=contents )




@app.route("/contact", methods=["Get", "Post"])
def contact():
    return render_template("contact.html")

@app.route("/sign-up", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        gender = request.form.get("gender")
        
        if password != confirm_password:
            flash("Password do not match, please try again lil boY")
            return render_template("register.html")
            # check if 
        check = User.query.filter_by(email=email).first()
        
        if check:
            flash("Email already exits")
            return render_template("register.html")
        new_user = User(
            username = username,
            email = email,
            password = generate_password_hash(password),
            gender = gender
        )
        db.session.add(new_user)
        db.session.commit()
        flash("User created succesfully, please login")
        return redirect('/login')

    return render_template("register.html")
 

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        email_check = User.query.filter_by(email= email).first()
        if email_check and check_password_hash(email_check.password, password):
            login_user(email_check)
            flash ("login succesful")
            return redirect(url_for('base'))
            
        else: 
            flash ("invalid email or password, please try again")
            return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/about", methods=["GET", "POST"])
def about():
    return render_template("about.html")


@app.route('/post', methods=["GET","POST"])
@login_required
def article():
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        author_id = current_user.id



        title_check =Blog.query.filter_by(title=title).first()
        if title_check:
            flash("title already exists, please choose another")
            return redirect(url_for("article"))

        new_post = Blog(
            title=title,
            content=content,
            author_id=author_id
        )

        db.session.add(new_post)
        db.session.commit()
        flash("Post submitted succesfully")
        return redirect(url_for('dashboard'))
    return render_template('post.html')
    

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if current_user.is_authenticated:
        user=current_user
        posts=Blog.query.filter_by(author_id =user.id).all()
        return render_template("dashboard.html",posts=posts)
    else:
        return redirect(url_for("login"))
    

@app.route("/posts/<int:id>", methods=["GET","POST"])
def get_post(id):
    post =Blog.query.get_or_404(id)
    return render_template("blog.html",post=post)

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    post_to_edit=Blog.query.get_or_404(id)
    if request.method== "POST":
        post_to_edit.content = request.form.get("content")
        db.session.commit()
        flash("post updated succesfully")
        return redirect(url_for("dashboard"))
    return render_template("edit.html", post=post_to_edit )


@app.route("/logout")
def logout():
    logout_user()
    flash("logout succesful sir/miss")
    return redirect(url_for("base"))


@app.route("/delete/<int:id>")
def delete(id):
    blog = Blog.query.get_or_404(id)
    db.session.delete(blog)
    db.session.commit()
    flash("Blog deleted succesfully")
    return redirect (url_for("dashboard"))
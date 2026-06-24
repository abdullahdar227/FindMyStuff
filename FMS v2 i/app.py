from flask import Flask, render_template, request, redirect, url_for, session
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)

app.secret_key = "findmystuffsecret"

UPLOAD_FOLDER = 'static/uploads'
ITEMS_FILE = 'items.txt'
USERS_FILE = 'users.txt'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create folders/files if not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

for file in [ITEMS_FILE, USERS_FILE]:
    if not os.path.exists(file):
        open(file, 'w').close()

# Home Page
@app.route('/')
def home():

    if 'user' not in session:
        return redirect(url_for('login'))

    all_items = []

    with open(ITEMS_FILE, 'r', encoding='utf-8') as file:

        lines = file.readlines()

        for line in lines:

            data = line.strip().split('|')

            if len(data) == 9:
                all_items.append(data)

    return render_template(
        'index.html',
        items=all_items
    )

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Check if user already exists
        with open(USERS_FILE, 'r') as file:
            users = file.readlines()

            for user in users:
                saved_username = user.strip().split('|')[0]

                if username == saved_username:
                    return "Username already exists!"

        # Save new user
        with open(USERS_FILE, 'a') as file:
            file.write(f"{username}|{password}\n")

        return redirect(url_for('login'))

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        with open(USERS_FILE, 'r') as file:

            users = file.readlines()

            for user in users:

                saved_username, saved_password = user.strip().split('|')

                if username == saved_username and password == saved_password:

                    session['user'] = username

                    return redirect(url_for('home'))

        return "Invalid Username or Password"

    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect(url_for('home'))

# Report Item
@app.route('/report', methods=['GET', 'POST'])
def report():

    # User must login first
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        item_name = request.form['item_name']
        description = request.form['description']
        category = request.form['category']
        location = request.form['location']
        time = datetime.now().strftime("%d-%m-%Y %H:%M")
        image = request.files['image']
        latitude = request.form['latitude']
        longitude = request.form['longitude']

        filename = ""

        if image:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        # Save item data
        with open(ITEMS_FILE, 'a', encoding='utf-8') as file:

            file.write(
                f"{item_name}|{description}|{category}|{location}|{filename}|{session['user']}|{time}|{latitude}|{longitude}\n"
            )

        return redirect(url_for('items'))

    return render_template('report.html')

# View Items
@app.route('/items')
def items():

    all_items = []

    with open(ITEMS_FILE, 'r', encoding='utf-8') as file:

        lines = file.readlines()

        for line in lines:

            data = line.strip().split('|')

            if len(data) == 9:
                all_items.append(data)

    return render_template('items.html', items=all_items)

# View All Users
@app.route('/users')
def users():

    if 'user' not in session:
        return redirect(url_for('login'))

    all_users = []

    with open(USERS_FILE, 'r') as file:

        users = file.readlines()

        for user in users:

            username = user.strip().split('|')[0]

            # Do not show current user
            if username != session['user']:
                all_users.append(username)

    return render_template('users.html', users=all_users)

# Chat System
@app.route('/chat/<username>', methods=['GET', 'POST'])
def chat(username):

    if 'user' not in session:
        return redirect(url_for('login'))

    current_user = session['user']

    # Create unique chat filename
    users_sorted = sorted([current_user, username])

    chat_file = f"chats/{users_sorted[0]}_{users_sorted[1]}.txt"

    # Create file if not exists
    if not os.path.exists(chat_file):
        open(chat_file, 'w').close()

    # Send Message
    if request.method == 'POST':

        message = request.form['message']

        time = datetime.now().strftime("%d-%m-%Y %H:%M")

        with open(chat_file, 'a', encoding='utf-8') as file:

            file.write(f"{current_user}|{message}|{time}\n")

    # Read Messages
    messages = []

    with open(chat_file, 'r', encoding='utf-8') as file:

        lines = file.readlines()

        for line in lines:

            data = line.strip().split('|')

            if len(data) == 3:
                messages.append(data)

    return render_template(
        'chat.html',
        messages=messages,
        username=username,
        current_user=current_user
    )

#Map Page
@app.route('/map')
def map_page():
    return render_template('map.html')



if __name__ == '__main__':
    app.run(debug=True)
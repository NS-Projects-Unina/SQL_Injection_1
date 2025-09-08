from flask import Flask, flash, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import text
import secrets
import logging
import base64


app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
logging.basicConfig(filename="suspicious.log", level=logging.WARNING)
logging.getLogger('werkzeug').disabled = True

# DB
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////server/data/impiegati.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['TEMPLATES_AUTO_RELOAD'] = True
db = SQLAlchemy(app)

matches = None
impiegato = None
contatoreAccessi = {}
blockList = []
# Struttura della tabella delle note
class Tabella(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    password = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    cognome = db.Column(db.String(100), nullable=False)
    stipendio = db.Column(db.Float, nullable=False)
    ruolo = db.Column(db.String(20), nullable=False)

    def __repr__(self):
        return f"<Tabella {self.id} - {self.username}>"

# Creazione delle tabelle e inserimento iniziale
with app.app_context():
    db.create_all()
    # Controlla se il direttore esiste già nel database
    direttore_in = Tabella.query.filter_by(username="MarioRossi").first()
    if not direttore_in:
        direttore = Tabella(nome="Mario", cognome="Rossi", password="MarioRossi01", username="MarioRossi", stipendio=5278.34, ruolo="Direttore")
        db.session.add(direttore)
        db.session.commit()

input_sospetti = ["OR", "AND", "--", "=", "SELECT", "'1'='1"]
@app.route("/")
def index():
    return render_template("login.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        client = request.headers.get("X-Real-IP", request.remote_addr)
        if client in blockList:
            return render_template("/accesso_vietato.html")
        for pattern in input_sospetti:
            if pattern in username:
                logging.warning(f"Possibile tentativo di SQL Injection dall'IP {client}")
                if client not in contatoreAccessi:
                    contatoreAccessi
                    contatoreAccessi[client] = 1
                else:
                    contatoreAccessi[client] += 1
                    if contatoreAccessi[client] >= 3:
                        blockList.append(client)
                break

        with app.app_context():

            #PREPARED STATEMENT
            query = db.session.execute(
            text('SELECT * FROM Tabella WHERE username =:username AND password =:password'),
            {'username': username, 'password': password})

            match = query.fetchone()
            if match:
                ruolo = match.ruolo
                session["Ruolo"] = base64.b64encode(ruolo.encode('utf-8')).decode('utf-8')  # Codifica in Base64

                if session["Ruolo"] == "RGlyZXR0b3Jl":
                    return redirect("/lista-impiegati") 
                else:
                    return redirect(f"/info-impiegato/{match.id}")
            else:
                flash("Credenziali errate", "error")
                return redirect("/")
    else:
        # Se la richiesta è GET, reindirizza alla pagina di login
        return redirect("/")
    
@app.route("/lista-impiegati")
def lista():
    new_query = db.session.execute(text('SELECT * FROM Tabella'))
    new_matches = new_query.fetchall()
    if request.method == "POST":
        return redirect("/<aggiungi-impiegato")
    return render_template("lista_impiegati.html", matches = new_matches) 

@app.route("/aggiungi-impiegato", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        dati = dict(request.form)
        with app.app_context():
            query = db.session.execute(text("SELECT * FROM Tabella WHERE username = :username"), {'username':dati["username"]})
            match = query.fetchall()
            if match:
                dati["username"] = ""
                flash("Username già in uso", "error")
                return render_template("/aggiungi_impiegato.html", dati = dati, error = "Username già in uso")
            else:
                new_impiegato = Tabella(nome=dati["nome"], cognome=dati["cognome"], password=dati["password"], username=dati["username"], stipendio=dati["stipendio"], ruolo=dati["ruolo"])
                db.session.add(new_impiegato)
                db.session.commit()
        return redirect("/lista-impiegati")
    return render_template("aggiungi_impiegato.html", dati = {})

@app.route("/info-impiegato/<int:id>", methods=["GET","POST"])
def infos(id):
    query = db.session.execute(
        text('SELECT * FROM Tabella WHERE id = :id'),
        {'id': id}
    )
    impiegato = query.fetchall()

    if request.method == "POST":
        if request.form.get("action") == "Modifica":
            return redirect(f"/modifica-impiegato/{id}")
        else:
            with app.app_context():
                query = db.session.execute(
                text('DELETE FROM Tabella WHERE id = :id'),
                {'id': id})
                db.session.commit() 
            return redirect("/lista-impiegati")
        
    return render_template("reserved.html", matches=impiegato, isDirettore=(session["Ruolo"] == "RGlyZXR0b3Jl"))

@app.route("/modifica-impiegato/<int:id>", methods=["GET", "POST"])
def edit(id):
    new_query = db.session.execute(text('SELECT * FROM Tabella WHERE id = :id'),
        {'id': id})
    match = new_query.fetchone()
    if request.method == "POST":
        nome = request.form.get("nome")
        cognome = request.form.get("cognome")
        username = request.form.get("username")
        password = request.form.get("password")
        stipendio = request.form.get("stipendio")
        ruolo = request.form.get("ruolo")
        with app.app_context():
            if session["Ruolo"] == "RGlyZXR0b3Jl":
                db.session.execute(
                    text(
                        '''
                        UPDATE Tabella SET nome = :nome, cognome = :cognome, username = :username,
                        password = :password, stipendio = :stipendio, ruolo = :ruolo WHERE id = :id
                        '''
                        ),
                    {
                        'nome': nome,
                        'cognome': cognome,
                        'username': username,
                        'password': password,
                        'stipendio': stipendio,
                        'ruolo': ruolo,
                        'id' : id
                    }
                )
            else:
                db.session.execute(
                    text(
                        '''
                        UPDATE Tabella SET nome = :nome, cognome = :cognome, username = :username,
                        password = :password WHERE id = :id
                        '''
                        ),
                    {
                        'nome': nome,
                        'cognome': cognome,
                        'username': username,
                        'password': password,
                        'id' : id
                    }
                )

            db.session.commit()
        return redirect(f"/info-impiegato/{id}")
    return render_template("modifica_impiegato.html", match = match, isDirettore=(session["Ruolo"] == "RGlyZXR0b3Jl"))

@app.route("/logout")
def logout():
    session["Ruolo"] = None
    return redirect("/login")
        
if __name__ == "__main__":
    # Configura il contesto SSL se necessario (modifica con i tuoi percorsi)
    #context=('/app/certificates/server.crt', '/app/certificates/server.key')
    app.run(debug=True, use_reloader=False, host="0.0.0.0", port=5173)

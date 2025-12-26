import random
from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "game_master_key" # Securely signs the session

@app.route('/')
def index():
    # The Landing Page: Asks for Name
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    # Save name and setup game
    session['name'] = request.form.get('player_name')
    return restart_logic()

def restart_logic():
    session['secret_number'] = random.randint(50, 100)
    session['attempts'] = 0
    session['history'] = []
    session['message'] = "I'm thinking of a number between 50 and 100."
    session['game_over'] = False
    return redirect(url_for('game'))

@app.route('/game', methods=['GET', 'POST'])
def game():
    if 'name' not in session: return redirect(url_for('index'))
    
    if request.method == 'POST' and not session.get('game_over'):
        guess = int(request.form.get('guess'))
        session['attempts'] += 1
        remaining = 10 - session['attempts']
        
        if guess == session['secret_number']:
            res = "Correct!"; session['message'] = f"🎉 WINNER! {session['name']}, you got it!"; session['game_over'] = True
        elif session['attempts'] >= 10:
            res = "Failed"; session['message'] = f"❌ Game Over! The number was {session['secret_number']}."; session['game_over'] = True
        elif guess < session['secret_number']:
            res = "Too Low"; session['message'] = f"Too Low! {remaining} chances left."
        else:
            res = "Too High"; session['message'] = f"Too High! {remaining} chances left."

        # Keep track of every guess for the final report
        session['history'].append({"round": session['attempts'], "guess": guess, "result": res})
        session.modified = True
        
    return render_template('game.html')

@app.route('/play_again')
def play_again():
    return restart_logic()

@app.route('/exit')
def exit_game():
    # We don't clear the session yet so the 'exit.html' can still see the name and history
    return render_template('exit.html')

if __name__ == '__main__':
    app.run(debug=True)